import React, {useEffect, useState} from 'react';
import { useNavigate } from 'react-router-dom';
import {useSearchParams} from "react-router";

const VerificationSuccessPage: React.FC = () => {
    const navigate = useNavigate();

    const handleLogin = () => {
        navigate('/login');
    };

    const [searchParams] = useSearchParams();
    const [message, setMessage] = useState("Verifying...");
    const [success, setSuccess] = useState(false);
    const token = searchParams.get("token");

    useEffect(() => {
        if (!token) {
            setMessage("Missing verification token.");
            return;
        }

        const verifyEmail = async () => {
            try {
                const res = await fetch("http://127.0.0.1:8000/users/verify-email", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({ token }),
                });

                if (!res.ok) {
                    const err = await res.json();
                    throw new Error(err.detail || "Verification failed.");
                }

                setMessage("Email verified successfully! You can now log in.");
                console.log(res);
                setSuccess(true);
            } catch (err) {
                console.log(err)
                // eslint-disable-next-line @typescript-eslint/ban-ts-comment
                // @ts-expect-error
                setMessage(err.message);
            }
        };

        verifyEmail();
    }, [token]);

    return (
        <div className="flex items-center justify-center min-h-screen bg-base-200">
            <div className="card w-full max-w-md shadow-xl bg-base-100">
                <div className="card-body flex flex-col items-center">
                    <h2 className="card-title text-center text-2xl font-bold mb-4">
                        Votre adresse e-mail a été vérifiée
                    </h2>
                    <p className="text-center mb-6">
                        {/*Félicitations&#x202F;! Votre adresse e-mail a été confirmée avec succès.<br />*/}
                        {/*Vous pouvez maintenant vous connecter à votre compte.*/}
                        {message}
                    </p>
                    {success && <button
                        className="btn btn-primary w-full"
                        onClick={handleLogin}
                    >
                        Se connecter
                    </button>}
                </div>
            </div>
        </div>
    );
};

export default VerificationSuccessPage;