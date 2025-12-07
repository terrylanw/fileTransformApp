import { Button } from '@mui/material'
import { createFileRoute, Link } from '@tanstack/react-router'

export const Route = createFileRoute('/')({
	component: Index,
})

function Index() {
	return (
		<>
			<div className="p-2 flex gap-2">
				<Button variant="outlined">
					<Link to="/" className="[&.active]:font-bold">
						Home
					</Link>
				</Button>
			</div>
		</>
	)
}
