// Supply verified launch details here. Nothing is connected to a wallet or API.
export const TOKEN = { ticker: '$GLOM', network: '', contract: '', buyUrl: '', chartUrl: '', xUrl: '' };

export function safeLink(value) {
  try { const url = new URL(value); return url.protocol === 'https:' && !url.username && !url.password ? url.href : ''; }
  catch { return ''; }
}
export function validContract(address, network) {
  if (network === 'evm') return /^0x[0-9a-fA-F]{40}$/.test(address);
  if (network !== 'solana' || !/^[1-9A-HJ-NP-Za-km-z]{32,44}$/.test(address)) return false;
  const alphabet = '123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz';
  let number = 0n;
  for (const character of address) number = number * 58n + BigInt(alphabet.indexOf(character));
  let bytes = 0;
  while (number > 0n) { bytes++; number >>= 8n; }
  return bytes + (address.match(/^1*/)?.[0].length || 0) === 32;
}
export const LINKS = { buy: safeLink(TOKEN.buyUrl), chart: safeLink(TOKEN.chartUrl), x: safeLink(TOKEN.xUrl) };
export const HAS_CONTRACT = validContract(TOKEN.contract, TOKEN.network);
