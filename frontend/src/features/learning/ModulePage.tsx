import {useNavigate, useParams} from "react-router";
import {useEffect, useState} from "react";
import {useLearning} from "../../context/LearningContext.tsx";
import Breadcrumbs from "../../components/ui/Breadcrumbs.tsx";
import type {LearningModule, Progress} from "../../types/learning.tsx";
import FileRow from "../../components/ui/FileRow.tsx";
import TrainLoader from "../../components/ui/TrainLoader.tsx";
import Alert from "../../components/ui/Alert.tsx";

function ModulePage() {
    const navigate = useNavigate();
    const [loading, setLoading] = useState<boolean>(true);
    const {moduleId} = useParams<{ moduleId: string }>();
    const [moduleDetails, setModuleDetails] = useState<LearningModule | null>(null);
    const {
        getModuleDetails,
        getAvailableModules,
        getModuleFiles,
        getModuleFile,
        postAssignmentFiles,
        getMyProgressOnModule,
        postMyProgressOnModule
    } = useLearning();
    const [moduleFiles, setModuleFiles] = useState<string[]>([]);
    const [urls, setUrls] = useState<string[]>([]);

    const [uploadedFiles, setUploadedFiles] = useState<File[]>([]);
    const [activateUpload, setActivateUpload] = useState<boolean>(false);

    const [progress, setProgress] = useState<Progress>();

    useEffect(() => {
        setLoading(true);

        const fetchModuleDetails = async () => {
            try {
                if (!moduleId) {
                    navigate("/learning");
                    return;
                }
                const res = await getModuleDetails(moduleId);
                setModuleDetails(res);

                const availableModules = await getAvailableModules();
                const isModuleAvailable = availableModules.some((module: LearningModule) => module.id === res.id);
                if (!isModuleAvailable) {
                    navigate("/learning");
                    return;
                }
            } catch (error) {
                console.error("Failed to fetch module details:", error);
                navigate("/learning");
                return;
            }

            try {
                const files = await getModuleFiles(moduleId);
                setModuleFiles(files);

                // Fetch all URLs in parallel for better performance
                const urlPromises = files.map(file =>
                    getModuleFile(moduleId, file).catch(error => {
                        console.error(`Failed to fetch file ${file}:`, error);
                        return null;
                    })
                );
                const urlsResult = await Promise.all(urlPromises);
                setUrls(urlsResult.filter(Boolean) as string[]);
            } catch (error) {
                console.error("Failed to fetch module files:", error);
            }
        };

        const fetchMyProgress = async () => {
            try {
                if (!moduleId) return;
                const progress = await getMyProgressOnModule(moduleId);

                if (!progress) {
                    const response = await postMyProgressOnModule(moduleId, "started");
                    setProgress(response);
                } else {
                    setProgress(progress);
                }


            } catch (error) {
                console.error("Failed to fetch progress:", error);
            }
        }
        fetchModuleDetails();
        fetchMyProgress();
        setLoading(false);
        // Remove 'urls' from dependency array to avoid infinite loop
    }, [moduleId, getModuleDetails, navigate, getAvailableModules, getModuleFiles, getModuleFile, getMyProgressOnModule, postMyProgressOnModule]);

    async function handleOnUploadFiles() {
        if (!moduleId) return;
        if (uploadedFiles.length === 0) {
            alert("Veuillez ajouter au moins un fichier avant de soumettre.");
            return;
        }

        setLoading(true);
        try {
            const response = await postAssignmentFiles(moduleId.toString(), uploadedFiles);
            if (response) {
                alert("Rendu soumis avec succès !");
                setUploadedFiles([]);
                setActivateUpload(false);
            } else {
                alert("Échec de la soumission du rendu. Veuillez réessayer.");
            }
        } catch (error) {
            console.error("Erreur lors de la soumission du rendu :", error);
            alert("Une erreur s'est produite lors de la soumission du rendu. Veuillez réessayer.");
        }
        setLoading(false);
    }

    return (
        <div className="px-4">
            <Breadcrumbs
                links={[
                    {label: "Accueil", url: "/"},
                    {label: "Learning", url: "/learning"},
                    {label: moduleDetails?.title || "Module", url: `/learning/${moduleId}`},
                ]}
            />

            <div className="my-4 px-12 flex flex-col gap-4">

                {/* Progress status*/}

                {progress?.date_of_validation && <Alert
                    message={`Félécitations! Votre formation a été validé le ${new Date(progress.date_of_validation).toLocaleDateString()}`}
                    type="alert-success"/>}
                {progress?.status === "submitted" && !progress?.date_of_validation && <Alert
                    message={`Votre travail a été soumis à l'évaluation le ${new Date(progress.submitted_at).toLocaleDateString()}`}
                    type="alert-info"/>}
                {progress?.submitted_at && progress?.status === "started" && <Alert
                    message={`Votre travail a été rejeté. Veuillez le corriger et le soumettre à nouveau.`}
                    type="alert-error"/>}

                {/* Module section */}

                <div tabIndex={0} className="collapse bg-base-100 border-base-300 border rounded-lg shadow-xs">
                    <input type="checkbox" className="peer"/>
                    <div className="collapse-title text-2xl font-bold">&#x1F4CB; {moduleDetails?.title}</div>
                    <div className="collapse-content text-sm">
                        <p className="text-justify">
                            <span className="font-bold">Description : </span>
                            {moduleDetails?.description}
                        </p>
                        <p className="text-justify">
                            <span className="font-bold">Métiers : </span>
                            {moduleDetails?.metiers?.map(m=>m.name).join(", ") || "Aucun métier associé"}
                        </p>
                        <p className="text-justify">
                            <span className="font-bold">Prérequis : </span>
                            {moduleDetails?.prerequisites?.length > 0
                                ? moduleDetails?.prerequisites.map((prereq: LearningModule) => prereq.title).join(", ")
                                : "Aucun prérequis associé"}
                        </p>
                        <p>
                            <span className="font-bold">Mise à jour le : </span>
                            {moduleDetails?.updated_at
                                ? new Date(moduleDetails.updated_at).toLocaleDateString("fr-FR")
                                : ""}
                        </p>
                        {progress?.started_at &&
                            <p>
                                <span className="font-bold">Commencé le : </span>
                                {new Date(progress.started_at).toLocaleDateString("fr-FR")}
                            </p>
                        }
                        {progress?.submitted_at &&
                            <p>
                                <span className="font-bold">Soumis le : </span>
                                {new Date(progress.started_at).toLocaleDateString("fr-FR")}
                            </p>
                        }
                        {progress && progress.date_of_validation &&
                            <p>
                                <span className="font-bold">Validé le : </span>
                                {new Date(progress?.date_of_validation).toLocaleDateString("fr-FR")}
                            </p>
                        }
                        {progress?.validated_by &&
                            <p>
                                <span className="font-bold">Validé par : </span>
                                {progress?.validated_by}
                            </p>
                        }
                    </div>
                </div>

                {/* Contenu section */}

                <div tabIndex={1} className="collapse bg-base-100 border-base-300 border rounded-lg shadow-xs">
                    <input type="checkbox" className="peer"/>
                    <div className="collapse-title text-2xl font-bold">&#x1F4DA; Contenu de la formation</div>
                    <div className="collapse-content text-sm">
                        {urls.length > 0 ? (
                                <ul>
                                    {urls?.length > 0 ? (
                                            urls.map((url, i) => {
                                                const fileName = moduleFiles[i];
                                                return (
                                                    <FileRow file={fileName} url={url} key={i}/>
                                                );
                                            })
                                        ) :
                                        <p>Aucun document</p>
                                    }
                                </ul>
                            ) :
                            (
                                <p>Aucun document disponible pour ce module.</p>
                            )
                        }
                    </div>
                </div>

                {/* Rendu section */}

                <div tabIndex={2}
                     className="collapse bg-base-100 border-base-300 border rounded-lg shadow-xs">
                    <input type="checkbox" className="peer"/>
                    <div className="collapse-title text-2xl font-bold">&#x1F393; Rendu</div>
                    <div className="collapse-content text-sm">
                        <ul className="list-disc pl-5">
                            <span className="font-bold">Instructions : </span>
                            <li className="text-justify">Une fois que vous avez terminé le module, vous devez soumettre
                                votre rendu pour la
                                validation de
                                votre formation.
                            </li>
                            <li className="text-justify"> Ajoutez autant de fichiers que nécessaire pour votre rendu en
                                cliquant sur le bouton
                                "Ajouter un fichier".
                            </li>
                            <li className="text-justify"> Attention, vous devez cliquer sur le bouton "Enregistrer" pour
                                valider votre rendu.
                            </li>
                            <li className="text-justify"> Attention, une fois le rendu est envoyé, vous ne pourrez plus
                                le modifier avant l'évaluation de votre formateur.
                            </li>
                        </ul>
                        <button className="btn btn-primary mx-auto block mt-3"
                                onClick={
                                    (e) => {
                                        if (activateUpload) {
                                            setActivateUpload(false);
                                            setUploadedFiles([]);
                                            e.target.innerHTML = "Activer la zone de dépot";
                                        } else {
                                            setActivateUpload(true);
                                            e.target.innerHTML = "Désactiver la zone de dépot";

                                        }

                                    }
                                }
                                disabled={progress?.status === "submitted" || !!progress?.date_of_validation}>
                            Activer la zone de dépot
                        </button>

                        {activateUpload &&
                            <div
                                className="flex flex-col bg-base-200 border-base-200 border rounded-xl shadow-md p-6 gap-6 mt-4">
                                <div>
                                    {uploadedFiles.length > 0 ? (
                                        <ul className="list-none pl-0">
                                            {uploadedFiles.map((file, index) => (
                                                <li
                                                    key={index}
                                                    className="flex items-center justify-between px-3 mb-2 rounded-lg bg-base-100 border border-base-200 shadow-sm hover:bg-base-100/50 transition w-full max-w-full overflow-hidden"
                                                    style={{wordBreak: "break-all"}}>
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
                                                        <span className="text-sm">{file.name}</span>
                                                    </div>
                                                    <button className="btn btn-square btn-error btn-ghost btn-sm my-1 ml-2"
                                                            onClick={() =>
                                                                setUploadedFiles((prev) => prev.filter((_, i) => i !== index))
                                                            }>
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
                                    ) : (
                                        <p className="text-base text-base-content/70 text-center py-2">
                                            Aucun dépôt pour le moment.
                                        </p>
                                    )}
                                </div>
                                <div className="flex flex-col sm:flex-row gap-4 p-2 justify-center items-center">
                                    <label
                                        className="max-w-full btn btn-primary btn-lg cursor-pointer flex items-center gap-2 shadow-md">
                                        <input
                                            type="file"
                                            className="hidden"
                                            multiple
                                            onChange={(e) =>
                                                setUploadedFiles((prev) => [
                                                    ...prev,
                                                    ...(e.target.files ? Array.from(e.target.files) : []),
                                                ])
                                            }
                                        />
                                        <svg
                                            xmlns="http://www.w3.org/2000/svg"
                                            fill="none"
                                            viewBox="0 0 24 24"
                                            strokeWidth={1.5}
                                            stroke="currentColor"
                                            className="size-6"
                                        >
                                            <path
                                                strokeLinecap="round"
                                                strokeLinejoin="round"
                                                d="M12 10.5v6m3-3H9m4.06-7.19-2.12-2.12a1.5 1.5 0 0 0-1.061-.44H4.5A2.25 2.25 0 0 0 2.25 6v12a2.25 2.25 0 0 0 2.25 2.25h15A2.25 2.25 0 0 0 21.75 18V9a2.25 2.25 0 0 0-2.25-2.25h-5.379a1.5 1.5 0 0 1-1.06-.44Z"
                                            />
                                        </svg>
                                        <span className="font-semibold">Ajouter un fichier</span>
                                    </label>
                                    <button className="btn btn-accent btn-lg flex items-center gap-2 shadow-md"
                                            onClick={handleOnUploadFiles}>
                                        <svg
                                            xmlns="http://www.w3.org/2000/svg"
                                            fill="none"
                                            viewBox="0 0 24 24"
                                            strokeWidth={1.5}
                                            stroke="currentColor"
                                            className="size-6"
                                        >
                                            <path
                                                strokeLinecap="round"
                                                strokeLinejoin="round"
                                                d="M9 8.25H7.5a2.25 2.25 0 0 0-2.25 2.25v9a2.25 2.25 0 0 0 2.25 2.25h9a2.25 2.25 0 0 0 2.25-2.25v-9a2.25 2.25 0 0 0-2.25-2.25H15m0-3-3-3m0 0-3 3m3-3V15"
                                            />
                                        </svg>
                                        <span className="font-semibold">Valider et envoyer</span>
                                    </button>
                                </div>
                            </div>}
                    </div>
                </div>
            </div>
            {loading && <TrainLoader/>}
        </div>
    );
}

export default ModulePage;