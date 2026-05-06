# Basic Continuation Token Demo

A minimal example of how to implement stateful pagination using continuation tokens.

## Concept
1. **Initial Request**: Client calls `/products`.
2. **Backend**: Returns a list of items and a `continuation_token` (Base64 encoded state).
3. **Next Request**: Client calls `/products?continuation_token=...`.
4. **Backend**: Decodes the token to find where it left off, then returns the next page.

## Running the Demo
1. Install dependencies:
   ```bash
   npm install express
   ```
2. Start the server:
   ```bash
   node server.js
   ```
3. Open `http://localhost:3000` in your browser.

## Why this is better
Unlike simple "page" numbers, the `continuation_token` can store complex state (filters, sort orders, IDs) which makes the backend more robust and the client logic simpler.
