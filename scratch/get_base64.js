const fs = require('fs');

const pythonScript = `f = '/var/www/coaccess/frontend/checkit/src/app/state/store.tsx'
c = open(f).read()

old_add = '    case "ADD_EVENT":\\n      return { ...state, events: [action.payload, ...state.events] };'
new_add = '    case "ADD_EVENT": {\\n      const exists = state.events.some(e => String(e.id) === String(action.payload.id));\\n      if (exists) return state;\\n      return { ...state, events: [action.payload, ...state.events] };\\n    }'

old_ws = '    case "WS_EVENT_UPDATED": {\\n      const idx = state.events.findIndex(e => e.id === action.payload.id);\\n      if (idx >= 0) {\\n        return { ...state, events: state.events.map(e => e.id === action.payload.id ? action.payload : e) };\\n      }\\n      return { ...state, events: [action.payload, ...state.events] };\\n    }'
new_ws = '    case "WS_EVENT_UPDATED": {\\n      const idx = state.events.findIndex(e => String(e.id) === String(action.payload.id));\\n      if (idx >= 0) {\\n        return { ...state, events: state.events.map(e => String(e.id) === String(action.payload.id) ? action.payload : e) };\\n      }\\n      return { ...state, events: [action.payload, ...state.events] };\\n    }'

open(f, 'w').write(c.replace(old_add, new_add).replace(old_ws, new_ws))
print('Patched store.tsx successfully!')
`;

console.log(Buffer.from(pythonScript).toString('base64'));
