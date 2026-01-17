export default function BeepAnimation() {
    return (
        <span className="relative flex h-2 w-2">
            {/* pulse ring */}
            <span className="absolute inline-flex h-full w-full animate-ping rounded-full bg-emerald-500" />

            {/* core dot */}
            <span className="relative inline-flex h-2 w-2 rounded-full bg-emerald-500" />
        </span>
    )
}
