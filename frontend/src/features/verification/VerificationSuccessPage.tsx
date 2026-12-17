import React, {useEffect, useState} from 'react';
import { useNavigate } from 'react-router-dom';
import {useSearchParams} from "react-router";
import api from '../../services/apiClient';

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
            setMessage("Token de vérification manquant.");
            return;
        }

        const verifyEmail = async () => {
            try {
                const res = await api.post("/users/verify-email", { token });
                if (res.status !== 200) {
                    throw new Error(res.data?.detail || "Verification failed.");
                }

                setMessage("Votre adresse e-mail a été vérifiée avec succès ! Vous pouvez vous connecter.");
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