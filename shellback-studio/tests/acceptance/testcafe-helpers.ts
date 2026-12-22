import { ClientFunction } from 'testcafe';

export function componentUrl(name: string): string {
  const supplied = process.env.TESTCAFE_APP_URL;
  if (!supplied) {
    return `http://127.0.0.1:8091/demo/components/${name}.html`;
  }
  const url = new URL(supplied);
  url.pathname = `/demo/components/${name}.html`;
  url.search = '';
  url.hash = '';
  return url.href;
}

export const applicationUrl = componentUrl('shellback-atom');
export const ledgerRowApplicationUrl = componentUrl('shellback-ledger-row');

export const atomDemoReady = ClientFunction(
  () =>
    document.querySelector('main')?.getAttribute('data-ready') === 'true' &&
    Boolean(customElements.get('shellback-atom')),
);

export async function ready(t: TestController): Promise<void> {
  await t
    .expect(atomDemoReady())
    .ok('The atom component demo must load its custom element and model', {
      timeout: 10000,
    });
}
