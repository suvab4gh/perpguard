# Web App

Current scaffold:

- Next.js
- TypeScript
- Solana wallet adapter

Implemented:

- Wallet provider with Phantom and Solflare adapters
- Dashboard shell that polls backend every 10 seconds
- Position, PnL, hedge-ratio, and vault stats panels
- Responsive styling in `app/globals.css`

## Run locally

1. Install dependencies:
	`npm install`
2. Copy env file:
	`copy .env.example .env.local`
3. Start dev server:
	`npm run dev`

4. Run frontend smoke test (after app is running):
	`npm run test:smoke`

Default app URL: `http://localhost:3000`

## Environment variables

- `NEXT_PUBLIC_RPC_URL` - Solana RPC endpoint
- `NEXT_PUBLIC_BOT_API_URL` - Hedge bot API base URL
- `NEXT_PUBLIC_DEMO_WALLET` - Fallback wallet when not connected

