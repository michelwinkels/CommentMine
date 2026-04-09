import { NextResponse } from "next/server";
import { DEMO_STATS } from "../../demo-data";

export async function GET() {
  return NextResponse.json(DEMO_STATS);
}
