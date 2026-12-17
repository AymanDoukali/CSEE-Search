import Breadcrumbs from "../../components/ui/Breadcrumbs.tsx";
import {useLearning} from "../../context/LearningContext.tsx";
import {useEffect, useState} from "react";
import {useNavigate} from "react-router-dom";
import type {LearningModule} from "../../types/learning.tsx";


function LearningPage() {
    const navigate = useNavigate();
    const {getModules, getAvailableModules} = useLearning();
    const [modules, setModules] = useState<LearningModule[] | []>([]);
    const [availableModules, setAvailableModules] = useState<LearningModule[] | []>([]);

    useEffect(() => {
        const fetchModules = async () => {
            try {
                const modules = await getModules();
                setModules(modules)
            } catch (error) {
                console.error("Failed to fetch modules:", error);
            }
            try {
                const availableModules = await getAvailableModules();
                setAvailableModules(availableModules);

            } catch (error) {
                console.error("Failed to fetch modules:", error);
            }

        };
        fetchModules();
    }, [getModules, getAvailableModules]);


    return (
        <div className="px-4">
            <Breadcrumbs links={[{label: "Accueil", url: "/"},
                {label: "Formations", url: "/learning"},]}/>

            <h1 className="text-3xl md:text-5xl font-bold text-center mb-4 text-primary">Formation</h1>


            <div className="py-4">

                {/*Mes formations*/}
                <legend className="fieldset-legend">Mes formations :</legend>
                <div
                    className="flex flex-row w-full gap-4 justify-center items-center flex-wrap border-neutral-100 border-2 py-6 px-20 rounded-lg">
                    {availableModules.map((module, index) => (
                        <button key={index} className="btn h-20 w-50 flex flex-col justify-center items-center"
                                onClick={() => navigate(`/learning/${module.id}`)}>
                            <h2 className="text-md font-bold">{module.title}</h2>
                            <p className="text-xs text-gray-600 text-start">{module.description.length > 40 ? module.description.substring(0, 40) + "..." : module.description}</p>
                        </button>
                    ))}

                </div>

                <legend className="fieldset-legend">Catalogue des formations :</legend>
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
                                if (availableModules.map((m) => m.id).includes(module.id)) {
                                    navigate(`/learning/${module.id}`);
                                }
                                else {
                                    alert("Vous n'avez pas accès à ce module. Veuillez d'abord le débloquer en suivant les modules précédents.");
                                }

                            }}>
                                <td>{availableModules.map((m) => m.id).includes(module.id) ?
                                    <span>&#x1F513; </span> //  open
                                    : <span>&#x1F512; </span> //  locked
                                }
                                    {index + 1}</td>
                                <th className="hover:cursor-pointer hover:text-primary">{module.title}</th>
                                <td>{module.description.length > 100 ? module.description.substring(0, 97) + "..." : module.description}</td>
                                <td>{module.prerequisites?.length > 0 ? module.prerequisites
                                        .map((prerequisite) => prerequisite.title)
                                        .join(";\n")
                                    : "Aucun"}</td>
                                <td>{module.metiers?.length > 0 ? module.metiers.map(metier=>metier.name).join(";\n") : "Aucun"}</td>
                                <td>{new Date(module.updated_at).toLocaleDateString()}</td>
                            </tr>
                        ))}
                        </tbody>
                    </table>
                </div>

                {/*Catalogue des formations*/}
            </div>
        </div>
    );
}

export default LearningPage;