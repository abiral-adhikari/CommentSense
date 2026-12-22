import { signIn } from "next-auth/react";

export const handleGoogleSignIn = () => signIn("google", { callbackUrl: "/" });
export const handleGithubSignIn = () => signIn("github", { callbackUrl: "/" });
