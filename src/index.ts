import { serve } from "bun";
import index from "./index.html";

// api endpoint's
import x from './api/x';
import youtube from './api/youtube'

const server = serve({
  routes: {
    // Serve index.html for all unmatched routes.
    "/*": index,
    '/api/x': x,
    '/api/youtube': youtube,
    "/api/hello/:name": async req => {
      const name = req.params.name;
      return Response.json({
        message: `Hello, ${name}!`,
      });
    },
  },

  development: process.env.NODE_ENV !== "production" && {
    // Enable browser hot reloading in development
    hmr: true,

    // Echo console logs from the browser to the server
    console: true,
  },
});

console.log(`🚀 Server running at ${server.url}`);
