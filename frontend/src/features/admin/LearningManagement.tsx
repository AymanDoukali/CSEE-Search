import Breadcrumbs from "../../components/ui/Breadcrumbs.tsx";
import {useLearning} from "../../context/LearningContext.tsx";
import {useEffect, useState} from "react";
import type {LearningModule} from "../../types/learning.tsx";
import {useNavigate} from "react-router";

export default function LearningManagement() {
    const navigate = useNavigate();
    const {getModules} = useLearning();
    const [modules, setModules] = useState<LearningModule[] | []>([]);

    useEffect(() => {
        const fetchModules = async () => {
            try {
                const modules = await getModules();
                setModules(modules)
            } catch (error) {
                console.error("Failed to fetch modules:", error);
            }
        };
        fetchModules();
    }, [getModules]);

    return (
        <div className="px-4">
            <Breadcrumbs links={[
                {label: "Accueil", url: "/"},
                {label: "Admin : Gestion des formations", url: "/admin/learning"}]}/>
            <div className="py-4">
                <h1 className="text-3xl md:text-5xl font-bold text-center mb-4 text-primary">Gestion des formations</h1>
                <div className="flex justify-between items-center mb-4">
                    <legend className="fieldset-legend">Catalogue des formations :</legend>
                    <button className="btn btn-primary" onClick={() => navigate("/admin/learning/create")}>
                        Créer une formation</button>
                </div>
                <div className="overflow-x-auto py-4">
                    <table className="table">
                        {/* head */}
                        <thead>
                        <tr>
                            <th className="w-[80px]"></th>
                            <th>Titre</th>
                            <th>Description</th>
                            <th>Prérequis</th>
                            <th>Métiers</th>
                            <th>Date màj</th>
                        </tr>
                        </thead>
                        <tbody>
                        {modules.map((module, index) => (
                            <tr key={index} className="hover:bg-base-200"
                                onClick={() => {
                                    navigate(`/admin/learning/${module.id}`);                                }}>
                                <td>{index + 1}</td>
                                <th className="hover:cursor-pointer hover:text-primary">{module.title}</th>
                                <td>{module.description.length > 100 ? module.description.substring(0, 97) + "..." : module.description}</td>
                                <td>{module.prerequisites?.length > 0 ? module.prerequisites
                                        .map((prerequisite) => prerequisite.title)
                                        .join(", ")
                                    : "Aucun"}</td>
                                <td>{module.metiers?.length > 0 ? module.metiers.map(m=>m.name).join(", ") : "Aucun"}</td>
                                <td>{new Date(module.updated_at).toLocaleDateString()}</td>
                            </tr>
                        ))}
                        </tbody>
                    </table>
                </div>
            </div>
        </div>
    );
}