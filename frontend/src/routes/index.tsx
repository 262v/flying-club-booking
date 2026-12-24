import { useQuery } from '@tanstack/react-query'
import { createFileRoute } from '@tanstack/react-router'
import { Button } from '@/components/ui/button'

export const Route = createFileRoute('/')({
  component: Placeholder,
})

async function fetchHealth(): Promise<{ status: string }> {
  const response = await fetch('/api/healthz')
  if (!response.ok) throw new Error(`healthz returned ${response.status}`)
  return (await response.json()) as { status: string }
}

function Placeholder() {
  const health = useQuery({ queryKey: ['healthz'], queryFn: fetchHealth })

  let status = 'checking…'
  if (health.isError) status = 'unreachable'
  else if (health.data) status = health.data.status

  return (
    <main className="mx-auto flex min-h-dvh max-w-md flex-col justify-center gap-6 p-6">
      <section className="rounded-card bg-surface p-6">
        <h1 className="text-title font-semibold">Flying Club Booking</h1>
        <p className="mt-2 text-label font-medium text-text-muted">
          Scaffold placeholder
        </p>
        <p className="mt-6 text-heading font-semibold">API: {status}</p>
      </section>
      <Button variant="secondary" onClick={() => void health.refetch()}>
        Check again
      </Button>
    </main>
  )
}
