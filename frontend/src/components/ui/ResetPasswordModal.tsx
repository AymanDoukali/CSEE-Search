import {useRef} from "react";
import {useAuth} from "../../context/AuthContext.tsx";
import type {User} from "../../types/auth.tsx";

function ResetPasswordModal() {
    const {requestPasswordReset} = useAuth()
    const emailRef = useRef<HTMLInputElement>(null);

    function handleEnterKey() {

    }

    async function handleSubmit() {
        try {
            if (emailRef.current && emailRef.current.value) {
                const email:User['email'] = emailRef.current.value;
                await requestPasswordReset(email);
                // Optionally, you can show a success message or close the modal
                alert('Un email de réinitialisation a été envoyé à ' + email);
            } else {
                alert('Veuillez entrer un email valide.');
            }
        } catch (error) {
            console.error('Erreur lors de la réinitialisation du mot de passe:\n', error);
            alert('Une erreur est survenue. Veuillez réessayer plus tard.');
        }
    }

    return (<>
            <div className="modal" role="dialog">
                <div className="modal-box py-0 px-0 w-auto">
                    <div className="fieldset border-base-300 rounded-boxborder p-4 my-0">

                        <h3 className="text-lg font-bold">Réinitialisation de votre mot de passe</h3>

                        <label className="label">Email</label>
                        <input
                            type="email"
                            className="input validator"
                            required
                            placeholder="Email"
                            title="L'adresse email doit être valide et se terminer par @csignaux.com"
                            ref={emailRef}
                            onKeyDown={handleEnterKey}
                        />
                        <button className="btn btn-primary mt-4"
                            // disabled={loading}
                                onClick={handleSubmit}>
                            Réinitialiser votre mot de passe
                        </button>
                    </div>
                </div>
                <label className="modal-backdrop" htmlFor="my_modal_7">Close</label>
            </div>
        </>
    )
}

export default ResetPasswordModal;