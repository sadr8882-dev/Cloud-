// Sums all incoming USDT (TRC-20) transfers to a Tron address using the public TronGrid API.
const USDT_CONTRACT = "TR7NHqjeKQxGTCi8q8ZY4pL8otSzgjLj6t";
const API = "https://api.trongrid.io/v1/accounts";

type Tx = { to: string; value: string; token_info?: { address?: string; decimals?: number } };

export async function fetchUsdtIncoming(address: string): Promise<number> {
  let total = 0;
  let url: string | null =
    `${API}/${address}/transactions/trc20?only_to=true&only_confirmed=true&limit=200&contract_address=${USDT_CONTRACT}`;
  for (let page = 0; url && page < 50; page++) {
    const res = await fetch(url);
    if (!res.ok) throw new Error(`TronGrid ${res.status}`);
    const json: { data?: Tx[]; meta?: { links?: { next?: string } } } = await res.json();
    for (const tx of json.data ?? []) {
      if (tx.to !== address || tx.token_info?.address !== USDT_CONTRACT) continue;
      total += Number(tx.value) / 10 ** (tx.token_info?.decimals ?? 6);
    }
    url = json.meta?.links?.next ?? null;
  }
  return total;
}
