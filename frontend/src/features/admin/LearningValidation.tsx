import Breadcrumbs from "../../components/ui/Breadcrumbs.tsx";
import type {UsersProgress} from "../../types/adminActions.tsx";
import {useAdminActions} from "../../context/AdminActions.tsx";
import {useEffect, useState} from "react";
import AssignmentModal from "../../components/ui/AssignmentModal.tsx";

export default function LearningValidation() {
    const {getUsersProgress, postValidation, refuseAssignment, deleteAssignment} = useAdminActions()
    const [usersProgress, setUsersProgress] = useState<UsersProgress[]>([]);
    const [searchProgress, setSearchProgress] = useState<string>("");
    const [selection, setSelection] = useState<UsersProgress | null>(null);

    useEffect(() => {
        const fetchUsersProgress = async () => {
            try {
                const res = await getUsersProgress();
                setUsersProgress(res.filter((progress: UsersProgress) => progress.status === "submitted"));
            } catch (error) {
                console.log(error);
                alert("Une erreur s'est produite au moment de la récupération des données de progression des utilisateurs")
            }
        }
        fetchUsersProgress();
    }, [getUsersProgress]);


    async function handleOnValidate(e:React.MouseEvent<HTMLButtonElement>, progress:UsersProgress) {
        e.stopPropagation();
        if (window.confirm(`Êtes-vous sûr de vouloir valider le rendu de ${progress.first} ${progress.last} pour le module ${progress.module_name} ?`)) {

            try{
                const res = await postValidation(progress.user_id, progress.module_id);
                setUsersProgress(usersProgress.map((p) => p.user_id === progress.user_id && p.module_id === progress.module_id ? {...p, status: res.status} : p));
                alert(`Le rendu de ${progress.first} ${progress.last} pour le module ${progress.module_name} a été validé avec succès.`);
            } catch (error) {
                console.error("Erreur lors de la validation du rendu :", error);
                alert("Une erreur s'est produite lors de la validation du rendu. Veuillez réessayer plus tard.");
            }
        }
        setSelection(null);

    }

    function handleOnView(e:React.MouseEvent<HTMLButtonElement>, progress : UsersProgress) {
        e.stopPropagation();
        setSelection(progress);
        // eslint-disable-next-line @typescript-eslint/ban-ts-comment
        // @ts-expect-error
        document.getElementById('my_modal_2').showModal()
    }

    async function handleOnReject(e: React.MouseEvent<HTMLButtonElement>, progress: UsersProgress) {
        e.stopPropagation();
        if (window.confirm(`Êtes-vous sûr de vouloir rejeter le rendu de ${progress.first} ${progress.last} pour le module ${progress.module_name} ?`)) {

            try{
                await refuseAssignment(progress.user_id, progress.module_id);
                await deleteAssignment(progress.user_id, progress.module_id);
                setUsersProgress(usersProgress.filter((p) => !(p.user_id === progress.user_id && p.module_id === progress.module_id)));
                alert(`Le rendu de ${progress.first} ${progress.last} pour le module ${progress.module_name} a été rejeté.`);
            } catch (error) {
                console.error("Erreur lors du rejet du rendu :", error);
                alert("Une erreur s'est produite lors de la validation du rendu. Veuillez réessayer plus tard.");
            }
        }
        setSelection(null);
    }

    return (
        <div className="px-4">
            <Breadcrumbs links={[{label: "Accueil", url: "/"},
                {label: "Admin : Validation des apprentissages", url: "/admin/learning-validation"},]}/>


            <div className="py-4">
                <h1 className="text-3xl md:text-5xl font-bold text-center mb-4 text-primary">Validation des
                    Apprentissages</h1>

                <legend className="fieldset-legend">Formations en attente de validation :</legend>

                <div className="fieldset flex flex-col justify-center gap-2 md:flex-row md:justify-between">
                    <label className="input mx-auto w-full">
                        <svg className="h-[1em] opacity-50" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
                            <g
                                strokeLinejoin="round"
                                strokeLinecap="round"
                                strokeWidth="2.5"
                                fill="none"
                                stroke="currentColor"
                            >
                                <circle cx="11" cy="11" r="8"></circle>
                                <path d="m21 21-4.3-4.3"></path>
                            </g>
                        </svg>
                        <input type="search"
                               className="w-full"
                               required
                               placeholder="Rechercher un prénom, un nom, un rôle ou un métier..."
                               onChange={(e) => setSearchProgress(e.target.value)}

                        />
                    </label>
                </div>
                <div className="overflow-x-auto py-4 mb-4" style={{maxHeight: 300, overflowY: "auto"}}>
                    <table className="table">
                        {/* head */}
                        <thead>
                        <tr>
                            <th>Utilisateur</th>
                            <th>Module</th>
                            <th>Statut</th>
                            <th></th>
                        </tr>
                        </thead>
                        <tbody>
                        {(() => {
                            const filtered = usersProgress.filter((progress: UsersProgress) => {
                                const searchLower = searchProgress.toLowerCase();
                                return progress.first.toLowerCase().includes(searchLower) ||
                                    progress.last.toLowerCase().includes(searchLower) ||
                                    progress.module_name.toLowerCase().includes(searchLower) ||
                                    progress.status.toLowerCase().includes(searchLower) ||
                                    (progress.first + " " + progress.last).toLowerCase().includes(searchLower) ||
                                    (progress.last + " " + progress.first).toLowerCase().includes(searchLower);
                            });
                            if (filtered.length === 0) {
                                return (
                                    <tr>
                                        <td colSpan={3} className="text-center text-gray-500">Aucun rendu à valider</td>
                                    </tr>
                                );
                            }
                            return filtered.map((progress: UsersProgress, index) => (
                                <tr key={index} className="hover:bg-base-200 cursor-pointer">
                                    <th>{progress.first + " " + progress.last}</th>
                                    <th>{progress.module_name}</th>
                                    <th>{progress.status}</th>
                                    <th className="flex justify-end w-full gap-2">
                                        <button className="btn btn-primary"
                                                onClick={(e) => handleOnView(e, progress)}>Consulter
                                        </button>
                                        <button className="btn btn-accent"
                                                onClick={(e)=>handleOnValidate(e, progress)}>Valider
                                        </button>
                                        <button className="btn btn-error"
                                                onClick={(e)=>handleOnReject(e, progress)}>Rejeter
                                        </button>
                                    </th>
                                </tr>
                            ));
                        })()}
                        </tbody>
                    </table>
                </div>
                {/* Open the modal using document.getElementById('ID').showModal() method */}
                {selection && <AssignmentModal userProgress={selection}/>}
            </div>
        </div>
    )
}