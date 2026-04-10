import { NextRequest, NextResponse } from "next/server";
import { DEMO_OPPORTUNITIES } from "../../demo-data";

export async function GET(
  _request: NextRequest,
  { params }: { params: { id: string } }
) {
  const id = parseInt(params.id);
  const opp = DEMO_OPPORTUNITIES.find((o) => o.id === id);
  if (!opp) {
    return NextResponse.json({ detail: "Not found" }, { status: 404 });
  }
  return NextResponse.json({ ...opp, comments: opp.comments || [] });
}

export async function PATCH(
  request: NextRequest,
  { params }: { params: { id: string } }
) {
  const id = parseInt(params.id);
  const opp = DEMO_OPPORTUNITIES.find((o) => o.id === id);
  if (!opp) {
    return NextResponse.json({ detail: "Not found" }, { status: 404 });
  }
  const body = await request.json();
  return NextResponse.json({ ...opp, ...body });
}
