// Writes studio/captions.md: the title, caption and file for each day's post.
import fs from 'node:fs';
const L = JSON.parse(fs.readFileSync(new URL('../src/data/lessons.json', import.meta.url), 'utf8'));
const tags = '#AmericanEnglish #EnglishPronunciation #SpokenEnglish #LearnEnglish #IndianEnglish';
const say = (l) => l.parts.map((p) => p.t + (p.gap ? ' ' : '')).join('');
fs.writeFileSync(new URL('../studio/captions.md', import.meta.url), `# Captions, one per day\n\nVideos are in \`studio/out/male/\` and \`studio/out/female/\`. When you upload, turn on the AI-generated content label: the voice is synthetic.\n\n${L.map((l) => `## Day ${l.n}: \`day-${String(l.n).padStart(2, '0')}.mp4\`

YouTube title:
\`\`\`
How Americans say “${l.word}” | Day ${l.n} of 30
\`\`\`
Caption:
\`\`\`
Day ${l.n}: ${l.name}

${l.word} = ${say(l)}

${l.tip}

Now say it out loud: “${l.line}”

Practise free: spare-accent.vercel.app/day/${l.n}

Your accent isn’t a mistake. This is an extra style you can switch on.

${tags}
\`\`\`
`).join('\n')}`);
