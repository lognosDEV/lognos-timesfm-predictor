import '@testing-library/jest-dom';

class ResizeObserverMock {
  observe(): void {}
  unobserve(): void {}
  disconnect(): void {}
}

Object.defineProperty(global, 'ResizeObserver', {
  configurable: true,
  value: ResizeObserverMock,
});
