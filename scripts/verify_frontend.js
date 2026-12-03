const fs = require('fs');

const html = fs.readFileSync('frontend/index.html', 'utf8');
const marker = '<script type="text/babel">';
const start = html.indexOf(marker);
if (start === -1) {
    console.error('Babel script tag not found!');
    process.exit(1);
}
const end = html.indexOf('</script>', start);
const code = html.substring(start + marker.length, end);
console.log('Found Babel code block:', code.length, 'characters.');

// Check for balanced braces / brackets / parentheses
let braces = 0, brackets = 0, parens = 0;
let inString = false, stringChar = '', inComment = false;

for (let i = 0; i < code.length; i++) {
    const ch = code[i];
    const next = code[i+1];

    if (inComment) {
        if (inComment === 'single' && (ch === '\n' || ch === '\r')) {
            inComment = false;
        } else if (inComment === 'multi' && ch === '*' && next === '/') {
            inComment = false;
            i++;
        }
        continue;
    }

    if (inString) {
        if (ch === '\\') {
            i++; // skip escaped character
        } else if (ch === stringChar) {
            inString = false;
        }
        continue;
    }

    if (ch === '/' && next === '/') {
        inComment = 'single';
        i++;
        continue;
    }
    if (ch === '/' && next === '*') {
        inComment = 'multi';
        i++;
        continue;
    }

    if (ch === '"' || ch === "'" || ch === '`') {
        inString = true;
        stringChar = ch;
        continue;
    }

    if (ch === '{') braces++;
    else if (ch === '}') braces--;
    else if (ch === '[') brackets++;
    else if (ch === ']') brackets--;
    else if (ch === '(') parens++;
    else if (ch === ')') parens--;
}

console.log('Balance check -> Braces:', braces, 'Brackets:', brackets, 'Parens:', parens);
if (braces === 0 && brackets === 0 && parens === 0) {
    console.log('SYNTAX AND ENCLOSURES PERFECTLY BALANCED!');
} else {
    console.error('Warning: Unbalanced enclosures detected!');
}
