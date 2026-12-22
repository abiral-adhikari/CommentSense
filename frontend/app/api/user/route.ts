import { getServerSession } from "next-auth";
import { options } from "../auth/[...nextauth]/options";
import User from "@/lib/model/userDetail.model";
import { connectToDB } from "@/lib/mongoose";

export async function GET() {
  const emailAddress = (await getServerSession(options))?.user?.email;
  if (!emailAddress) return Response.json([], { status: 401 });
  await connectToDB();
  return Response.json(await User.find({ emailAddress }).limit(1));
}

export async function POST(request: Request) {
  const emailAddress = (await getServerSession(options))?.user?.email;
  if (!emailAddress) return Response.json({}, { status: 401 });
  const body = await request.json();
  const profile: Record<string, string> = {};
  for (const key of [
    "firstname",
    "surname",
    "image",
    "phoneNumber",
    "address",
    "country",
    "dateOfBirth",
    "education",
  ]) {
    if (typeof body[key] === "string") profile[key] = body[key];
  }
  await connectToDB();
  await User.updateOne({ emailAddress }, { $set: profile }, { upsert: true });
  return Response.json({ saved: true });
}
