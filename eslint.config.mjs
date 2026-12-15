const browserGlobals = [
  'Blob', 'CSS', 'Element', 'FileReader', 'FormData', 'Image', 'URL', 'URLSearchParams',
  'Uint8Array', 'clearInterval', 'clearTimeout', 'console', 'crypto', 'document', 'fetch',
  'history', 'localStorage', 'location', 'matchMedia', 'navigator', 'performance', 'setInterval',
  'setTimeout', 'window'
];
const sharedGlobals = ['adminData', 'adminHtml', 'api', 'esc', 'loadAppData', 'notify', 'openEditPost', 'renderApp'];

export default [
  {
    files: ['frontend/**/*.js'],
    languageOptions: {
      ecmaVersion: 'latest',
      sourceType: 'script',
      globals: Object.fromEntries([...browserGlobals, ...sharedGlobals].map(name => [name, 'readonly']))
    },
    rules: {
      'no-undef': 'error',
      'no-unused-vars': ['error', { argsIgnorePattern: '^_', varsIgnorePattern: '^_|^adminHtml$' }],
      'no-unreachable': 'error',
      'no-dupe-keys': 'error',
      'no-constant-condition': 'error'
    }
  }
];
