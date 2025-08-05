import {useAdminActions} from "../../context/AdminActions.tsx";
import {useState} from "react";
import type {Metier} from "../../types/adminActions.tsx";
import Breadcrumbs from "../../components/ui/Breadcrumbs.tsx";
import TrainLoader from "../../components/ui/TrainLoader.tsx";

function ProPage() {
    const {metiers, addMetier, deleteMetier} = useAdminActions();
    const [loading, setLoading] = useState<boolean>(false);
    const [newMetier, setNewMetier] = useState<string>("");


    async function handleDelete(metier: Metier) {
        if (window.confirm(`Êtes-vous sûr de vouloir supprimer le métier "${metier.name}" ?`)) {
            try {
                setLoading(true);

                await deleteMetier(metier.name);
            } catch (error) {
                console.error("Failed to delete metier:", error);
            }
        }
        setLoading(false);

    }

    async function handleOnAdd() {
        setLoading(true);
        if (!newMetier.trim()) {
            alert("Le nom du métier ne peut pas être vide.");
            return;
        }

        try {
            const addedMetier = await addMetier(newMetier);
        } catch (error) {
            console.error("Failed to add metier:", error);
            alert("Erreur lors de l'ajout du métier. Veuillez réessayer.");
        } finally {
            setNewMetier(""); // Clear input field after adding
            setLoading(false);
        }
    }

    return (
        <div className="px-4">
            {loading && <TrainLoader/>}
            <Breadcrumbs links={[
                {label: "Acceuil", url: "/"},
                {label: "Admin : Gestion des métiers", url: "/admin/metiers"}]}/>
            <h1 className="text-3xl md:text-5xl font-bold text-center mb-4 text-primary">Gestion des métiers</h1>
            {/*<div className="flex flex-col justify-center gap-2 md:flex-row md:justify-between">*/}
            <div className="w-full max-w-2xl mx-auto bg-base-100 shadow-lg rounded-xl p-6">
                <div className="flex w-full gap-2 items-center rounded-lg px-3 py-2 shadow-sm mb-8">
                    <input
                        type="text"
                        placeholder="Ajouter un métier..."
                        className="input input-bordered w-full focus:ring-2 focus:ring-primary transition"
                        value={newMetier}
                        onChange={(e) => setNewMetier(e.target.value)}
                        onKeyDown={(e) => {
                            if (e.key === 'Enter') {
                                e.preventDefault(); // Prevent form submission
                                handleOnAdd();
                            }
                        }}
                    />
                    <button className="btn btn-primary btn-md rounded-lg shadow hover:scale-105 transition-transform"
                            onClick={() => handleOnAdd()}>
                        Ajouter
                    </button>
                </div>
                <ul className="list-none pl-0">
                    {metiers.map((metier, index) => (
                        <li
                            key={index}
                            className="flex items-center justify-between px-3 mb-2 rounded-lg bg-base-100 border border-base-200 shadow-sm hover:bg-base-100/50 transition"
                        >
                            <div className="flex items-center gap-3">
                                <svg
                                    xmlns="http://www.w3.org/2000/svg"
                                    className="size-5 text-primary"
                                    fill="none"
                                    viewBox="0 0 24 24"
                                    strokeWidth={1.5}
                                    stroke="currentColor"
                                >
                                    <path
                                        strokeLinecap="round"
                                        strokeLinejoin="round"
                                        d="M12 16v-4m0 0V8m0 4h4m-4 0H8m8-4v8a2 2 0 01-2 2H6a2 2 0 01-2-2V8a2 2 0 012-2h8a2 2 0 012 2z"
                                    />
                                </svg>
                                <span className="text-sm">{metier.name}</span>
                            </div>
                            <button className="btn btn-square btn-error btn-ghost btn-sm my-1"
                                    onClick={() =>

                                        handleDelete(metier)}
                            >
                                <svg xmlns="http://www.w3.org/2000/svg" fill="none"
                                     viewBox="0 0 24 24" strokeWidth={1.5} stroke="currentColor"
                                     className="size-6">
                                    <path strokeLinecap="round" strokeLinejoin="round"
                                          d="m14.74 9-.346 9m-4.788 0L9.26 9m9.968-3.21c.342.052.682.107 1.022.166m-1.022-.165L18.16 19.673a2.25 2.25 0 0 1-2.244 2.077H8.084a2.25 2.25 0 0 1-2.244-2.077L4.772 5.79m14.456 0a48.108 48.108 0 0 0-3.478-.397m-12 .562c.34-.059.68-.114 1.022-.165m0 0a48.11 48.11 0 0 1 3.478-.397m7.5 0v-.916c0-1.18-.91-2.164-2.09-2.201a51.964 51.964 0 0 0-3.32 0c-1.18.037-2.09 1.022-2.09 2.201v.916m7.5 0a48.667 48.667 0 0 0-7.5 0"/>
                                </svg>
                            </button>
                        </li>
                    ))}
                </ul>
            </div>
            {/*</div>*/}
        </div>
    );
}

export default ProPage;