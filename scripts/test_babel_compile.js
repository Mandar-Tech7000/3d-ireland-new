const fs = require('fs');

const babelCode = fs.readFileSync('scripts/babel.min.js', 'utf8');

// Set up global Babel in Node
const vm = require('vm');
const context = { console, process, setTimeout, clearTimeout };
vm.createContext(context);
vm.runInContext(babelCode, context);

const Babel = context.Babel;
console.log("Babel loaded successfully. Version:", Babel.version);

const html = fs.readFileSync('frontend/index.html', 'utf8');
const match = html.match(/<script type="text\/babel">([\s\S]*?)<\/script>/);

if (!match) {
    console.error("No <script type=\"text/babel\"> found in index.html!");
    process.exit(1);
}

const sourceCode = match[1];
console.log("Found source code, length:", sourceCode.length);

try {
    const result = Babel.transform(sourceCode, {
        presets: ['react']
    });
    console.log("SUCCESS! Babel compiled JSX and ES6 without any errors!");
    console.log("Compiled output length:", result.code.length);
} catch (err) {
    console.error("BABEL COMPILATION ERROR!");
    console.error(err.message);
    if (err.loc) {
        console.error("At line:", err.loc.line, "column:", err.loc.column);
        const lines = sourceCode.split('\n');
        const start = Math.max(0, err.loc.line - 5);
        const end = Math.min(lines.length, err.loc.line + 5);
        for (let i = start; i < end; i++) {
            console.error(`${i + 1}: ${lines[i]}`);
        }
    }
}
