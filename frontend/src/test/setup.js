import '@testing-library/jest-dom/vitest'

// jsdom has no IntersectionObserver; framer-motion's whileInView needs it.
if (typeof globalThis.IntersectionObserver === 'undefined') {
  class IntersectionObserver {
    constructor(callback) { this.callback = callback }
    observe() {}
    unobserve() {}
    disconnect() {}
    takeRecords() { return [] }
  }
  globalThis.IntersectionObserver = IntersectionObserver
  globalThis.IntersectionObserverEntry = function IntersectionObserverEntry() {}
}
