import type { NextApiRequest, NextApiResponse } from 'next';

export default async function handler(
  req: NextApiRequest,
  res: NextApiResponse,
) {
  if (req.method !== 'GET') {
    return res.status(405).json({ error: 'Method not allowed' });
  }

  try {
    // Basic health check
    res.status(200).json({
      status: 'ok',
      timestamp: new Date().toISOString(),
      service: 'wren-ui',
      agenticMode: process.env.ENABLE_AGENTIC_MODE === 'true',
    });
  } catch (error: any) {
    res.status(500).json({
      status: 'error',
      error: error.message,
    });
  }
}
