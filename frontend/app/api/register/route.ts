import UserLogin from "@/lib/model/userLogin.model";
import { connectToDB } from "@/lib/mongoose";
import { NextRequest, NextResponse } from "next/server";
const bcrypt = require("bcrypt");
const validator = require("validator");

export async function POST(request: Request) {
  try {
    await connectToDB();

    const body = await request.json();
    const { username, email, password } = body;

    //Checking if the data are empty
    if (
      ![username, email, password].every(
        (v) => typeof v === "string" && v.trim(),
      ) ||
      !validator.isEmail(email) ||
      password.length < 8
    ) {
      return new NextResponse(
        JSON.stringify({
          message:
            "Enter a name, valid email and at least eight password characters.",
        }),
        {
          status: 400,
        },
      );
    }

    //checking if password and email are same
    if (validator.equals(email, password)) {
      return new NextResponse(
        JSON.stringify({ message: "Password and email shouldn't be same" }),
        {
          status: 400,
        },
      );
    }

    // Check if the user already exists
    const isExists = await UserLogin.findOne({ email: email });

    if (isExists) {
      return new NextResponse(
        JSON.stringify({ message: "User Already exists" }),
        { status: 422 },
      );
    }

    // Hash the password
    const passwordHash = await bcrypt.hash(password, 12);

    //storing the data into database
    const createprofile = await UserLogin.create({
      username,
      email,
      password: passwordHash,
    });

    return new NextResponse(JSON.stringify({ id: createprofile._id }), {
      status: 200,
    });
  } catch (error: any) {
    console.error(error.message); // Log the error for debugging purposes
    return new NextResponse(
      JSON.stringify({ message: "Could not create account" }),
      {
        status: 500,
      },
    );
  }
}
