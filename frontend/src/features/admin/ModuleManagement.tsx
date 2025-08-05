import Breadcrumbs from "../../components/ui/Breadcrumbs.tsx";
import {useNavigate, useParams} from "react-router";
import {useLearning} from "../../context/LearningContext.tsx";
import {useEffect, useState} from "react";
import type {LearningModule} from "../../types/learning.tsx";
import {useAdminActions} from "../../context/AdminActions.tsx";

export default function ModuleManagement({isNew}: { isNew?: boolean }) {
    const navigate = useNavigate();
    const {moduleId} = useParams<{ moduleId: string }>();

    const {
        getModuleDetails, getModules,
        // getModuleFile, getModuleFiles
    } = useLearning();
    const {
        metiers,
        postModuleMetier,
        deleteModuleMetier,
        postModulePrerequisite,
        deleteModulePrerequisite,
        updateModuleMetadata,
        deleteModule,
        createModule
    } = useAdminActions();
    const [module, setModule] = useState<LearningModule>(
        {
            id: NaN,
            title: "",
            description: "",
            prerequisites: [],
            metiers: [],
            created_at: "",
            updated_at: "",
            is_restricted: false,
            folder_name: "",
        } as LearningModule
    );
    const [modules, setModules] = useState<LearningModule[]>([]);

    // const [moduleFiles, setModuleFiles] = useState<string[]>([]);
    // const [urls, setUrls] = useState<string[]>([]);
    // const [uploadedFiles, setUploadedFiles] = useState<File[]>([]);

    useEffect(() => {
        const fetchModuleDetails = async () => {
            if (moduleId) {
                try {
                    const moduleDetails = await getModuleDetails(moduleId);
                    console.log(moduleDetails);
                    setModule(moduleDetails);
                } catch (error) {
                    console.error("Failed to fetch module details:", error);
                }
            }
        };
        fetchModuleDetails();
    }, [moduleId, getModuleDetails]);

    useEffect(() => {

        const fetchModules = async () => {
                try {
                    const modulesList = await getModules();
                    setModules(modulesList);
                } catch (error) {
                    console.error("Failed to fetch modules:", error);
                }
            }
        ;
        fetchModules();
    }, [getModules]);


    // useEffect(() => {
    //     const fetchModuleFiles = async () => {
    //         try {
    //             const files = await getModuleFiles(moduleId);
    //             setModuleFiles(files);
    //
    //             // Fetch all URLs in parallel for better performance
    //             const urlPromises = files.map(file =>
    //                 getModuleFile(moduleId, file).catch(error => {
    //                     console.error(`Failed to fetch file ${file}:`, error);
    //                     return null;
    //                 })
    //             );
    //             const urlsResult = await Promise.all(urlPromises);
    //             setUrls(urlsResult.filter(Boolean) as string[]);
    //         } catch (error) {
    //             console.error("Failed to fetch module files:", error);
    //         }
    //     }
    //     fetchModuleFiles();
    // }, [getModuleFile, getModuleFiles, moduleId]);

    const handleOnEdit = async (isChecked = module.is_restricted) => {
        if (module.id && module.title && module.description) {
            const response = await updateModuleMetadata(module.id, {
                title: module.title,
                description: module.description,
                is_restricted: isChecked,
                folder_name: module.folder_name,
            });
            console.log(response);
        }
    }
    return (
        <div className="px-4">
            <Breadcrumbs links={[
                {label: "Acceuil", url: "/"},
                {label: "Admin : Gestion des modules", url: "/admin/learning"},
                {label: "Catalogue des modules", url: "/admin/learning/modules"}

            ]}/>
            <div className="py-4">
                <h1 className="text-3xl md:text-5xl font-bold text-center mb-4 text-primary">Gestion du module :</h1>
                <h1 className="text-3xl md:text-5xl font-bold text-center mb-4 text-primary">{module?.title}</h1>
                <div className="fieldset">
                    <legend className="fieldset-legend">Titre :</legend>
                    <input type="text"
                           className="input join-item w-full"
                           placeholder="Titre du module"
                           value={module?.title}
                           maxLength={80}
                           onChange={(e) => module && setModule({...module, title: e.target.value})}
                           onBlur={async () => await handleOnEdit()}
                    />
                    <legend className="fieldset-legend">Description :</legend>
                    <textarea className="textarea w-full m-0"
                              placeholder="Description du module"
                              value={module?.description}
                              onChange={(e) => setModule({...module, description: e.target.value})}
                              onBlur={async () => await handleOnEdit()}
                              rows={10}
                    ></textarea>

                    <legend className="fieldset-legend">Prérequis :</legend>

                    <input
                        type="checkbox"
                        className="checkbox"
                        checked={module.is_restricted}
                        onChange={async (e) => {
                            const isChecked = e.target.checked;
                            if (!isChecked) {
                                setModule({
                                    ...module,
                                    is_restricted: false,
                                    prerequisites: [],
                                    metiers: []
                                });
                            } else {
                                setModule({
                                    ...module,
                                    is_restricted: true
                                });
                            }
                            await handleOnEdit(isChecked);
                        }}
                    />
                    <p>{module.is_restricted ? "true" : "false"}</p>

                    {module.is_restricted && (
                        <>
                            <legend className="fieldset-legend">Modules :</legend>
                            <div className="flex flex-col gap-2">
                                {modules.filter((mod) => mod.id !== module?.id)
                                    .map((mod, index) => (
                                        <label key={index} className="label">
                                            <input type="checkbox"
                                                   defaultChecked={module.prerequisites.filter(pr => pr.id === mod.id).length > 0}
                                                   className="checkbox"
                                                   onChange={
                                                       async (e) => {
                                                           if (e.target.checked) {
                                                               if (moduleId) {
                                                                   const response = await postModulePrerequisite(module.id, mod.id);
                                                                   console.log(response);
                                                               }
                                                               setModule({
                                                                   ...module,
                                                                   prerequisites: [...module.prerequisites, mod]
                                                               });
                                                           } else {
                                                               if (moduleId) {
                                                                   const response = await deleteModulePrerequisite(module.id, mod.id);
                                                                   console.log(response);
                                                               }
                                                               setModule({
                                                                   ...module,
                                                                   prerequisites: module.prerequisites.filter(pr => pr.id !== mod.id)
                                                               });
                                                           }
                                                       }
                                                   }/>
                                            {mod.title}
                                        </label>
                                    ))}


                                <p>Required modules
                                    : {module.prerequisites.map(pr => pr.title).join(", ") || "None"}</p>
                            </div>

                            <legend className="fieldset-legend">Métiers :</legend>
                            <div className="flex flex-col gap-2">
                                {metiers.map((metier, index) => (
                                    <label key={index} className="label">
                                        <input
                                            type="checkbox"
                                            checked={module.metiers.map(m => m.name).includes(metier.name)}
                                            className="checkbox"
                                            onChange={async (e) => {
                                                const isChecked = e.target.checked;
                                                if (isChecked) {
                                                    if (moduleId) {
                                                        await postModuleMetier(module.id, metier.id);
                                                    }
                                                    setModule((prev) => ({
                                                        ...prev,
                                                        metiers: prev.metiers.map(m => m.name).includes(metier.name)
                                                            ? prev.metiers
                                                            : [...prev.metiers, metier],
                                                    }));
                                                } else {
                                                    if (moduleId) {
                                                        await deleteModuleMetier(module.id, metier.id);
                                                    }
                                                    setModule((prev) => ({
                                                        ...prev,
                                                        metiers: prev.metiers.filter((pr) => pr.name !== metier.name),
                                                    }));
                                                }
                                            }}
                                        />
                                        {metier.name}
                                    </label>
                                ))}
                                <p>Restricted to the following professions
                                    : {module.metiers.map(m => m.name).join(", ") || "None"}</p>
                            </div>
                        </>

                    )}
                </div>


                {/*Content management*/}
                {/*<div*/}
                {/*    className="flex flex-col bg-base-200 border-base-200 border rounded-xl shadow-md p-6 gap-6 mt-4">*/}
                {/*    <div>*/}
                {/*        {moduleFiles.length > 0 ? (*/}
                {/*            <ul className="list-none pl-0">*/}
                {/*                {moduleFiles.map((file, index) => (*/}
                {/*                    <li*/}
                {/*                        key={index}*/}
                {/*                        className="flex items-center justify-between px-3 mb-2 rounded-lg bg-base-100 border border-base-200 shadow-sm hover:bg-base-100/50 transition"*/}
                {/*                    >*/}
                {/*                        <div className="flex items-center gap-3">*/}
                {/*                            <svg*/}
                {/*                                xmlns="http://www.w3.org/2000/svg"*/}
                {/*                                className="size-5 text-primary"*/}
                {/*                                fill="none"*/}
                {/*                                viewBox="0 0 24 24"*/}
                {/*                                strokeWidth={1.5}*/}
                {/*                                stroke="currentColor"*/}
                {/*                            >*/}
                {/*                                <path*/}
                {/*                                    strokeLinecap="round"*/}
                {/*                                    strokeLinejoin="round"*/}
                {/*                                    d="M12 16v-4m0 0V8m0 4h4m-4 0H8m8-4v8a2 2 0 01-2 2H6a2 2 0 01-2-2V8a2 2 0 012-2h8a2 2 0 012 2z"*/}
                {/*                                />*/}
                {/*                            </svg>*/}
                {/*                            <span className="text-sm">{file}</span>*/}
                {/*                        </div>*/}
                {/*                        <button className="btn btn-square btn-error btn-ghost btn-sm my-1"*/}
                {/*                                onClick={() =>*/}
                {/*                                    setModuleFiles((prev) => prev.filter((_, i) => i !== index))*/}
                {/*                                }>*/}
                {/*                            <svg xmlns="http://www.w3.org/2000/svg" fill="none"*/}
                {/*                                 viewBox="0 0 24 24" strokeWidth={1.5} stroke="currentColor"*/}
                {/*                                 className="size-6">*/}
                {/*                                <path strokeLinecap="round" strokeLinejoin="round"*/}
                {/*                                      d="m14.74 9-.346 9m-4.788 0L9.26 9m9.968-3.21c.342.052.682.107 1.022.166m-1.022-.165L18.16 19.673a2.25 2.25 0 0 1-2.244 2.077H8.084a2.25 2.25 0 0 1-2.244-2.077L4.772 5.79m14.456 0a48.108 48.108 0 0 0-3.478-.397m-12 .562c.34-.059.68-.114 1.022-.165m0 0a48.11 48.11 0 0 1 3.478-.397m7.5 0v-.916c0-1.18-.91-2.164-2.09-2.201a51.964 51.964 0 0 0-3.32 0c-1.18.037-2.09 1.022-2.09 2.201v.916m7.5 0a48.667 48.667 0 0 0-7.5 0"/>*/}
                {/*                            </svg>*/}
                {/*                        </button>*/}
                {/*                    </li>*/}
                {/*                ))}*/}
                {/*            </ul>*/}
                {/*        ) : (*/}
                {/*            <p className="text-base text-base-content/70 text-center py-2">*/}
                {/*                Aucun dépôt pour le moment.*/}
                {/*            </p>*/}
                {/*        )}*/}
                {/*        {uploadedFiles.map((file, index) => (*/}
                {/*            <li*/}
                {/*                key={index}*/}
                {/*                className="flex items-center justify-between px-3 mb-2 rounded-lg bg-base-100 border border-base-200 shadow-sm hover:bg-base-100/50 transition"*/}
                {/*            >*/}
                {/*                <div className="flex items-center gap-3">*/}
                {/*                    <svg*/}
                {/*                        xmlns="http://www.w3.org/2000/svg"*/}
                {/*                        className="size-5 text-primary"*/}
                {/*                        fill="none"*/}
                {/*                        viewBox="0 0 24 24"*/}
                {/*                        strokeWidth={1.5}*/}
                {/*                        stroke="currentColor"*/}
                {/*                    >*/}
                {/*                        <path*/}
                {/*                            strokeLinecap="round"*/}
                {/*                            strokeLinejoin="round"*/}
                {/*                            d="M12 16v-4m0 0V8m0 4h4m-4 0H8m8-4v8a2 2 0 01-2 2H6a2 2 0 01-2-2V8a2 2 0 012-2h8a2 2 0 012 2z"*/}
                {/*                        />*/}
                {/*                    </svg>*/}
                {/*                    <span className="text-sm">{file.name}</span>*/}
                {/*                </div>*/}
                {/*                <button className="btn btn-square btn-error btn-ghost btn-sm my-1"*/}
                {/*                        onClick={() =>*/}
                {/*                            setUploadedFiles((prev) => prev.filter((_, i) => i !== index))*/}
                {/*                        }>*/}
                {/*                    <svg xmlns="http://www.w3.org/2000/svg" fill="none"*/}
                {/*                         viewBox="0 0 24 24" strokeWidth={1.5} stroke="currentColor"*/}
                {/*                         className="size-6">*/}
                {/*                        <path strokeLinecap="round" strokeLinejoin="round"*/}
                {/*                              d="m14.74 9-.346 9m-4.788 0L9.26 9m9.968-3.21c.342.052.682.107 1.022.166m-1.022-.165L18.16 19.673a2.25 2.25 0 0 1-2.244 2.077H8.084a2.25 2.25 0 0 1-2.244-2.077L4.772 5.79m14.456 0a48.108 48.108 0 0 0-3.478-.397m-12 .562c.34-.059.68-.114 1.022-.165m0 0a48.11 48.11 0 0 1 3.478-.397m7.5 0v-.916c0-1.18-.91-2.164-2.09-2.201a51.964 51.964 0 0 0-3.32 0c-1.18.037-2.09 1.022-2.09 2.201v.916m7.5 0a48.667 48.667 0 0 0-7.5 0"/>*/}
                {/*                    </svg>*/}
                {/*                </button>*/}
                {/*            </li>*/}
                {/*        ))}*/}
                {/*</ul>*/}
                {/*)*/}
                {/*)}*/}

                {/*</div>*/}
                {/*<div className="flex flex-col sm:flex-row gap-4 p-2 justify-center items-center">*/}
                {/*    <label*/}
                {/*        className="max-w-full btn btn-primary btn-lg cursor-pointer flex items-center gap-2 shadow-md">*/}
                {/*        <input*/}
                {/*            type="file"*/}
                {/*            className="hidden"*/}
                {/*            multiple*/}
                {/*            onChange={(e) =>*/}
                {/*                setUploadedFiles((prev) => [*/}
                {/*                    ...prev,*/}
                {/*                    ...(e.target.files ? Array.from(e.target.files) : []),*/}
                {/*                ])*/}
                {/*            }*/}
                {/*        />*/}
                {/*        <svg*/}
                {/*            xmlns="http://www.w3.org/2000/svg"*/}
                {/*            fill="none"*/}
                {/*            viewBox="0 0 24 24"*/}
                {/*            strokeWidth={1.5}*/}
                {/*            stroke="currentColor"*/}
                {/*            className="size-6"*/}
                {/*        >*/}
                {/*            <path*/}
                {/*                strokeLinecap="round"*/}
                {/*                strokeLinejoin="round"*/}
                {/*                d="M12 10.5v6m3-3H9m4.06-7.19-2.12-2.12a1.5 1.5 0 0 0-1.061-.44H4.5A2.25 2.25 0 0 0 2.25 6v12a2.25 2.25 0 0 0 2.25 2.25h15A2.25 2.25 0 0 0 21.75 18V9a2.25 2.25 0 0 0-2.25-2.25h-5.379a1.5 1.5 0 0 1-1.06-.44Z"*/}
                {/*            />*/}
                {/*        </svg>*/}
                {/*        <span className="font-semibold">Ajouter un fichier</span>*/}
                {/*    </label>*/}
                {/*</div>*/}
                {/*    </label>*/}
                {/*    <button className="btn btn-accent btn-lg flex items-center gap-2 shadow-md"*/}
                {/*            onClick={handleOnUploadFiles}>*/}
                {/*        <svg*/}
                {/*            xmlns="http://www.w3.org/2000/svg"*/}
                {/*            fill="none"*/}
                {/*            viewBox="0 0 24 24"*/}
                {/*            strokeWidth={1.5}*/}
                {/*            stroke="currentColor"*/}
                {/*            className="size-6"*/}
                {/*        >*/}
                {/*            <path*/}
                {/*                strokeLinecap="round"*/}
                {/*                strokeLinejoin="round"*/}
                {/*                d="M9 8.25H7.5a2.25 2.25 0 0 0-2.25 2.25v9a2.25 2.25 0 0 0 2.25 2.25h9a2.25 2.25 0 0 0 2.25-2.25v-9a2.25 2.25 0 0 0-2.25-2.25H15m0-3-3-3m0 0-3 3m3-3V15"*/}
                {/*            />*/}
                {/*        </svg>*/}
                {/*        <span className="font-semibold">Valider et envoyer</span>*/}
                {/*    </button>*/}
                {/*</div>*/}
                {/*    <p>module files: {moduleFiles.join(",") || "None"}</p>*/}
                {/*    <p>uploaded files: {uploadedFiles.map(file => file.name).join(",") || "None"}</p>*/}
                {/*</div>*/}

                {/* Actions */}
                <>
                    <div
                        className="p-4 pt-2 bg-base-100/50 rounded-lg shadow-sm flex items-center justify-end w-full mt-2">
                        <div
                            className="flex flex-col md:flex-row justify-end items-stretch md:items-center md:mt-8 mt-10 gap-2 md:gap-4">
                            <button className={`btn ${moduleId ? "btn-error" : "btn-accent"} w-[128px]`}
                                    onClick={async () => {
                                        if (module.id) {
                                            if (window.confirm("Êtes-vous sûr de vouloir supprimer ce module ? Cette action est irréversible.")) {
                                                try {
                                                    await deleteModule(module.id);
                                                    navigate("/admin/learning");
                                                } catch (error) {
                                                    console.error("Failed to delete module:", error);
                                                    alert("Une erreur est survenue lors de la suppression du module.");
                                                }
                                            }
                                        } else
                                        {
                                            try {
                                                const res = await createModule({
                                                    title: module.title,
                                                    description: module.description,
                                                    is_restricted: module.is_restricted,
                                                    folder_name: module.title,
                                                });

                                                alert("Module créé avec succès !");
                                                for (const m of module.metiers) {
                                                    await postModuleMetier(res.id, m.id);
                                                }
                                                alert("Module métiers mis à jour avec succès !");
                                                for (const prerequisite of module.prerequisites) {
                                                    await postModulePrerequisite(res.id, prerequisite.id);
                                                }
                                                alert("Module prérequis mis à jour avec succès !");
                                                alert("Vous pouvez maintenant ajouter des contenus à votre module dans le dossier de la formation.\nVous allez être redirigé vers la liste des modules.");
                                                navigate("/admin/learning");
                                            } catch (error) {
                                                console.error("Failed to create module:", error);
                                                alert("Une erreur est survenue lors de la création du module.");
                                            }
                                        }
                                    }}
                            >{moduleId ? "Supprimer" : "Ajouter"}
                            </button>
                        </div>
                        {/*:*/}
                        {/*<button className="btn btn-primary mt-8"*/}
                        {/*    // onClick={handleOnAdd}*/}
                        {/*>Ajouter</button>*/}
                    </div>
                </>
            </div>
        </div>
    )
}