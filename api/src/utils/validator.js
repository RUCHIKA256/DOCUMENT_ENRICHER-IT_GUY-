export function validateDocumentPayload(body) {
    if (!body) return "request body is required";

    const { source_type, content, url } = body;

    if (!source_type) return "source_type is required";
    if (source_type !== "text" && source_type !== "url")
        return "source_type must be 'text' or 'url'";


    if (source_type === "text") {
        if (!content || typeof content !== "string")
            return "content is required for source_type=text";

        const trimmed = content.trim();

        if (trimmed.length < 20)
            return "content is too short (minimum 20 characters)";

        if (trimmed.length > 20000)
            return "content is too large (max 20000 characters)";
    }

    if (source_type === "url") {
        if (!url || typeof url !== "string")
            return "url is required for source_type=url";

        const trimmedUrl = url.trim();

        if (!trimmedUrl.startsWith("http://") && !trimmedUrl.startsWith("https://"))
            return "url must start with http:// or https://";

        if (trimmedUrl.length > 2000)
            return "url is too long (max 2000 characters)";

        try {
            new URL(trimmedUrl);
        } catch (err) {
            return "invalid url format";
        }
    }

    return null;
}
