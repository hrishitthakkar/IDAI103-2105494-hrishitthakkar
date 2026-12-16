// KhetiSaathi – Netlify Function that calls the Gemini API.
// The key stays on the server and never reaches the browser.
//
// Key order:
// 1. API_KEY  – your own Gemini key from aistudio.google.com (set in Netlify > Keys and secrets)
// 2. Otherwise the SDK uses Netlify AI Gateway's injected GEMINI_API_KEY + GOOGLE_GEMINI_BASE_URL

import { GoogleGenAI } from "@google/genai";

const SYSTEM_PROMPT = `You are KhetiSaathi, a friendly farming advisor for small farmers.
Rules:
- Give advice that is specific to the farmer's country, region and season. Never give generic global advice.
- Use simple words a farmer with no technical background can understand.
- Format the answer in Markdown exactly like this:
  ### Quick summary
  One or two sentences.
  ### What to do
  A numbered list of 3 to 5 actions. After each action, add a new line starting with "**Why:**" and one short reason.
  ### Watch out for
  2 or 3 bullet points about risks (pests, weather, water).
- Only suggest pesticides or chemicals that are legal in that country, and always say to follow the label and local guidance.
- If you are not sure about something local, say so and suggest the farmer check with the local agriculture office.
- Do not make up statistics, prices or government schemes.`;

const ALLOWED_MODELS = ["gemini-2.5-flash", "gemini-2.5-flash-lite", "gemini-1.5-flash"];
const LENGTHS = { Short: 500, Medium: 900, Detailed: 1500 };

function makeClient() {
  const ownKey = Netlify.env.get("API_KEY");
  if (ownKey) return new GoogleGenAI({ apiKey: ownKey.trim().replace(/^["']|["']$/g, "") });
  return new GoogleGenAI({}); // Netlify AI Gateway credentials
}

export default async (req) => {
  if (req.method !== "POST") {
    return Response.json({ error: "Use POST" }, { status: 405 });
  }

  let body;
  try {
    body = await req.json();
  } catch {
    return Response.json({ error: "Bad request" }, { status: 400 });
  }

  const { country, region, crop, stage, month, prefs = [], question } = body;
  if (!region || !question) {
    return Response.json({ error: "Region and question are required." }, { status: 400 });
  }

  const model = ALLOWED_MODELS.includes(body.model) ? body.model : "gemini-2.5-flash";
  const temperature = Math.min(1, Math.max(0, Number(body.temperature ?? 0.3)));
  const maxOutputTokens = LENGTHS[body.length] ?? 900;

  const prompt =
    `Farmer location: ${region}, ${country}\n` +
    `Month: ${month}\n` +
    `Crop: ${crop || "not decided yet"}\n` +
    `Crop stage: ${stage}\n` +
    `Farming preferences: ${prefs.length ? prefs.join(", ") : "none"}\n` +
    `Question: ${question}`;

  const config = { systemInstruction: SYSTEM_PROMPT, temperature, maxOutputTokens };
  // Gemini 2.5 models "think" by default, which uses up the token budget. Turn it off for short, fast answers.
  if (model.startsWith("gemini-2.5")) config.thinkingConfig = { thinkingBudget: 0 };

  try {
    const ai = makeClient();
    const result = await ai.models.generateContent({ model, contents: prompt, config });
    const answer = result.text;
    return Response.json({ answer: answer || "Gemini didn't return an answer. Try again." });
  } catch (e) {
    const msg = String(e?.message || e);
    return Response.json({ error: msg.slice(0, 300) }, { status: 502 });
  }
};

export const config = { path: "/api/advice" };
