import lessons from '../data/lessons.json';
import speaking from '../data/speaking.json';
import kannada from '../data/kannada.json';
import faq from '../data/faq.json';
// A plain-text summary for AI assistants: https://llmstxt.org
export const GET = ({ site }) => { const u = (p) => new URL(p, site).href; return new Response(`# Spare Accent

> Free spoken English practice for Indian speakers. Thirty one-minute video lessons in American pronunciation, everyday sentences to fix, role-play conversations, casual talk drills and a beginner page in Kannada. No sign-up. The voices are AI-generated.

## Practice pages

- [Fix everyday sentences](${u('/speaking')}): ${speaking.flatMap((t) => t.items).length} sentences that often go wrong, with the natural version, the reason and audio
- [Conversations](${u('/conversations')}): role-plays for a job interview, team call, small talk, coffee shop, phone call and polite disagreement
- [Casual talk](${u('/casual')}): timed quick replies and a "keep talking" drill for people who are fluent at work but freeze in casual talk
- [English for Kannada speakers](${u('/kannada')}): ${kannada.flatMap((t) => t.items).length} words, phrases and sentences for complete beginners in three levels, explained in Kannada, with audio and a listening game

## Pronunciation lessons

${lessons.map((l) => `- [Day ${l.n}: ${l.name}](${u(`/day/${l.n}`)}): “${l.word}”. ${l.tip}`).join('\n')}

## Questions

${faq.map((f) => `### ${f.q}\n\n${f.a}`).join('\n\n')}
`, { headers: { 'Content-Type': 'text/plain; charset=utf-8' } }); };
