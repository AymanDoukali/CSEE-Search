import {useNavigate, useParams} from "react-router";
import {useEffect, useState} from "react";
import {useLearning} from "../../context/LearningContext.tsx";
import Breadcrumbs from "../../components/ui/Breadcrumbs.tsx";
import type {LearningModule} from "../../types/learning.tsx";
import FileRow from "../../components/ui/FileRow.tsx";
import TrainLoader from "../../components/ui/TrainLoader.tsx";

function ModulePage() {
    const navigate = useNavigate();
    const [loading, setLoading] = useState<boolean>(true);
    const {moduleId} = useParams<{ moduleId: string }>();
    const [moduleDetails, setModuleDetails] = useState<LearningModule | null>(null);
    const {getModuleDetails, getAvailableModules, getModuleFiles, getModuleFile} = useLearning();
    const [moduleFiles, setModuleFiles] = useState<string[]>([]);
    const [urls, setUrls] = useState<string[]>([]);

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

        fetchModuleDetails();
        setLoading(false);
        // Remove 'urls' from dependency array to avoid infinite loop
    }, [moduleId, getModuleDetails, navigate, getAvailableModules, getModuleFiles, getModuleFile]);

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
                <div tabIndex={0} className="collapse bg-base-100 border-base-300 border rounded-lg shadow-xs">
                    <input type="checkbox" className="peer"/>
                    <div className="collapse-title text-2xl font-bold">&#x1F4CB; {moduleDetails?.title}</div>
                    <div className="collapse-content text-sm">
                        <p>
                            <span className="font-bold">Description : </span>
                            {moduleDetails?.description}
                        </p>
                        <p>
                            <span className="font-bold">Métiers : </span>
                            {moduleDetails?.metiers?.join(", ") || "Aucun métier associé"}
                        </p>
                        <p>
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
                        <p>
                            <span className="font-bold">Commencé le : </span>
                            {moduleDetails?.created_at
                                ? new Date(moduleDetails.created_at).toLocaleDateString("fr-FR")
                                : ""}
                        </p>
                    </div>
                </div>

                <div tabIndex={1} className="collapse bg-base-100 border-base-300 border rounded-lg shadow-xs">
                    <input type="checkbox" className="peer"/>
                    <div className="collapse-title text-2xl font-bold">&#x1F4DA; Contenu de la formation</div>
                    <div className="collapse-content text-sm">
                        {/*<p>*/}
                        {/*    <span className="font-bold">Documents : </span>*/}
                        {/*    {moduleDetails?.description}*/}
                        {/*</p>*/}
                        {/*{moduleFiles.length > 0 ? (*/}
                        {/*    <ul className="list-disc pl-5">*/}
                        {/*        {moduleFiles.map((file, index) => (*/}
                        {/*            <li key={index}>*/}
                        {/*                <a*/}
                        {/*                    href={`/api/modules/${moduleId}/files/${file}`}*/}
                        {/*                    target="_blank"*/}
                        {/*                    rel="noopener noreferrer"*/}
                        {/*                >*/}
                        {/*                    {file}*/}
                        {/*                </a>*/}
                        {/*            </li>*/}
                        {/*        ))}*/}
                        {/*    </ul>*/}
                        {/*) : (*/}
                        {/*    <p>Aucun document disponible pour ce module.</p>*/}
                        {/*)}*/}

                        {urls.length > 0 ? (
                                <ul>
                                    {urls?.length > 0 ? (
                                            urls.map((url, i) => {
                                                const fileName = moduleFiles[i];
                                                return (
                                                    // <li key={i}
                                                    //     className="flex items-center justify-between p-2 border-b border-gray-200 hover:bg-gray-50">
                                                    //     <a href={url}
                                                    //        target="_blank"
                                                    //        rel="noopener noreferrer"
                                                    //        className="btn btn-link">{fileName}</a>
                                                    //     <div
                                                    //         className="flex gap-2">
                                                    //         <a href={url}
                                                    //            download={fileName}
                                                    //            className="btn btn-ghost text-primary">Télécharger</a>
                                                    //     </div>
                                                    // </li>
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

                <div tabIndex={2}
                     className="collapse bg-base-100 border-base-300 border rounded-lg shadow-xs">
                    <input type="checkbox" className="peer"/>
                    <div className="collapse-title text-2xl font-bold">&#x270D; Rendu</div>
                    <div className="collapse-content text-sm">
                        <p>
                            <span className="font-bold">Documents : </span>
                            {moduleDetails?.description}
                        </p>
                    </div>
                </div>
            </div>
            {loading && <TrainLoader />}
        </div>
    );
}

export default ModulePage;