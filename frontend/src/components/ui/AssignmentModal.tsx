import FileRow from "./FileRow.tsx";
import {useAdminActions} from "../../context/AdminActions.tsx";
import {useEffect, useState} from "react";
import type {MyFile, UsersProgress} from "../../types/adminActions.tsx";

export default function AssignmentModal({userProgress}: {userProgress: UsersProgress}) {
    const {getUserModuleAssignments, getUserModuleAssignment} = useAdminActions();
    const [files, setFiles] = useState<MyFile[]>([]);
    const [urls, setUrls] = useState<string[]>([]);

    useEffect(() => {
        const fetchFiles = async () => {
            try {
                const res = await getUserModuleAssignments(userProgress.user_id, userProgress.module_id);
                setFiles(res);
            } catch (error) {
                console.error("Error fetching user module assignments:", error);
                alert("Une erreur s'est produite lors de la récupération des fichiers de l'utilisateur");
            }
        };
        fetchFiles();
    }, [getUserModuleAssignments, userProgress.user_id, userProgress.module_id]);

    useEffect(() => {
        const fetchUrls = async () => {
            try {
                const urlsArray: string[] = [];
                for (const file of files) {
                    const url = await getUserModuleAssignment(userProgress.user_id, userProgress.module_id, file.filename);
                    urlsArray.push(url);
                }
                setUrls(urlsArray);
            } catch (error) {
                console.error("Error fetching user module assignment URLs:", error);
                alert("Une erreur s'est produite lors de la récupération des URLs des fichiers");
            }
        };
        if (files.length > 0) {
            fetchUrls();
        }
    }, [files, getUserModuleAssignment, userProgress.module_id, userProgress.user_id]);


    return (
        <dialog id="my_modal_2" className="modal">
            <div className="modal-box">
                <h2 className="font-bold text-lg text-center">{userProgress.module_name}</h2>
                <h3 className="font-bold text-lg text-center mb-2">
                    Consultation du rendu de {userProgress.first} {userProgress.last}
                </h3>
                {urls.length > 0 ? (
                        urls.map((url, index) =>
                                <FileRow key={index} file={files[index].filename} url={url}/>
                        ))
                    :
                    <p>Aucun rendu n'a été trouvé</p>}
            </div>
            <form method="dialog" className="modal-backdrop">
                <button>close</button>
            </form>
        </dialog>
    );
}