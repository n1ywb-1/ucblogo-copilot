import type { DevServerConfig } from '@web/dev-server';

const hmr = process.argv.includes('--hmr');

const config: DevServerConfig = {
  open: '/demo/',
  watch: !hmr,
  nodeResolve: {
    exportConditions: ['browser', 'development'],
  },
  plugins: [],
};

export default config;
