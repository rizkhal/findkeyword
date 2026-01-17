import fetcher from "@/lib/fetcher"

export function search(query: string, maxResults = 10) {
  return fetcher.post("/api/youtube/search", {
    query,
    max_results: maxResults,
  })
}
