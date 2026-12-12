import type { NextApiRequest, NextApiResponse } from 'next';

export default async function handler(
  req: NextApiRequest,
  res: NextApiResponse,
) {
  if (req.method !== 'POST') {
    return res.status(405).json({ error: 'Method not allowed' });
  }

  const { id } = req.query;

  if (!id || typeof id !== 'string') {
    return res.status(400).json({ error: 'Invalid response ID' });
  }

  try {
    const aiServiceUrl = process.env.AI_SERVICE_URL || 'http://localhost:5555';

    const response = await fetch(
      `${aiServiceUrl}/v2/stream/agent_ask/${id}/cancellation`,
      {
        method: 'POST',
      },
    );

    if (!response.ok) {
      if (response.status === 404) {
        return res.status(404).json({ error: 'Turn not found' });
      }
      throw new Error(`AI service returned ${response.status}`);
    }

    const data = await response.json();
    res.status(200).json(data);
  } catch (error: any) {
    console.error('Cancel error:', error);
    res.status(500).json({ error: error.message });
  }
}
