import { useState } from "react"
import type { FlowStep } from "./flowData"

interface FlowCardProps {
  flow: FlowStep
}

export default function FlowCard({ flow }: FlowCardProps) {
  const [open, setOpen] = useState(false)

  return (
    <div className="border p-4 rounded-lg mb-4 bg-blue-50 shadow">
      <div
        onClick={() => setOpen(!open)}
        className="cursor-pointer font-semibold text-blue-700"
      >
        {flow.title}
      </div>
      <p className="text-sm text-gray-600">{flow.summary}</p>
      {open && (
        <ul className="mt-2 list-disc list-inside text-sm text-gray-800">
          {flow.steps.map((step, idx) => (
            <li key={idx}>{step}</li>
          ))}
        </ul>
      )}
    </div>
  )
}
