import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import vm from 'node:vm';

const source = (file) => readFileSync(new URL('../assets/' + file, import.meta.url), 'utf8');
const settle = () => new Promise(resolve => setImmediate(resolve));

function environment(variant) {
  class HTML extends EventTarget {
    dataset = {};
  }
  const section = new HTML();
  const cartSection = new HTML();
  cartSection.dataset.sectionId = 'cart-drawer';
  const form = { fields: { id: String(variant), quantity: '2' } };
  class Component extends HTML {
    refs = { variantId: { value: String(variant) }, liveRegion: {} };
    connectedCallback() {}
    disconnectedCallback() {}
    closest() { return section; }
    querySelector(selector) {
      if (selector === 'form') return form;
      if (selector === 'input[name="id"]') return this.refs.variantId;
      return null;
    }
    querySelectorAll() { return []; }
  }
  const registered = new Map();
  const calls = [];
  const errors = [];
  const context = vm.createContext({
    AbortController, Component, HTMLElement: HTML, URL,
    Event, EventTarget, setTimeout, clearTimeout,
    FormData: class extends Map { constructor(form) { super(Object.entries(form.fields)); } },
    customElements: { get: tag => registered.get(tag), define: (tag, cls) => registered.set(tag, cls) },
    window: { location: { href: 'https://example.test/products/lamp?variant=' + variant } },
    document: Object.assign(new EventTarget(), { querySelectorAll: () => [cartSection] }),
    ThemeEvents: { variantSelected: 'variant:selected', variantUpdate: 'variant:update', cartUpdate: 'cart:update' },
    Theme: { routes: { cart_add_url: '/cart/add.js' } },
    CartAddEvent: class extends Event { constructor(...args) { super('cart:add'); this.args = args; } },
    CartErrorEvent: class extends Event { constructor() { super('cart:error'); } },
    cartPerformance: { measureFromEvent() {} },
    fetchConfig: (type, options) => ({ method: 'POST', headers: { 'X-Type': type }, ...options }),
    fetch: async (url, options) => {
      calls.push({ url, options });
      return { json: async () => url === '/cart.js' ? { items: [] } : { sections: {} } };
    },
    console: { error: (...args) => errors.push(args) },
  });
  vm.runInContext(source('product-form.js').replace(/^import .*;\n/gm, '').replace('export class ', 'class '), context);
  const component = new (registered.get('product-form-component'))();
  component.dataset.productId = 'abc';
  return { component, calls, errors, section, context, registered };
}

for (const [label, variant] of [['wired lamp', 401], ['portable lamp', 402]]) {
  test(label + ' submits only the selected variant, quantity and cart sections', async () => {
    const { component, calls, errors } = environment(variant);
    const submit = new Event('submit', { cancelable: true });
    component.handleSubmit(submit);
    await settle();
    assert.equal(submit.defaultPrevented, true);
    assert.deepEqual(calls.map(call => call.url), ['/cart/add.js', '/cart.js']);
    const request = calls[0].options;
    assert.equal(request.headers.Accept, 'text/html');
    assert.equal(request.headers['X-Type'], 'javascript');
    assert.deepEqual(Object.fromEntries(request.body), { id: String(variant), quantity: '2', sections: 'cart-drawer' });
    assert.deepEqual(errors, []);
  });
}

test('queued purchases after color selection batch the selected variants only', async () => {
  const { component, calls, errors, section } = environment(401);
  component.connectedCallback();
  section.dispatchEvent(new Event('variant:selected'));
  component.handleSubmit(new Event('submit', { cancelable: true }));
  assert.deepEqual(calls, []);
  section.dispatchEvent(Object.assign(new Event('variant:update'), {
    detail: { data: { productId: 'abc' }, resource: { id: '401' } },
  }));
  await settle();
  assert.deepEqual(calls.map(call => call.url), ['/cart/add.js', '/cart.js']);
  assert.deepEqual(JSON.parse(calls[0].options.body), {
    items: [{ id: 401, quantity: 1 }],
    sections: 'cart-drawer',
  });
  assert.deepEqual(errors, []);
  component.disconnectedCallback();
});

test('newsletter price reads the ordinary variant price', () => {
  const { context, registered } = environment(401);
  vm.runInContext(source('product-price.js').replace(/^import .*;\n/gm, ''), context);
  const price = new (registered.get('product-price'))();
  const welcome = {};
  const data = vm.runInContext('new HTMLElement()', context);
  data.dataset.welcomePrice = '49,50 €';
  price.nextElementSibling = { matches: () => true, querySelector: () => welcome };
  price.querySelector = () => data;
  price.connectedCallback();
  assert.equal(welcome.textContent, '49,50 €');
  price.disconnectedCallback();
});

