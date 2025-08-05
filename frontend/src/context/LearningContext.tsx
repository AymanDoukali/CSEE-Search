import {createContext, type ReactNode, useContext} from "react";
import api from "../services/apiClient.tsx";
import type {LearningContextType} from "../types/learning.tsx";

const LearningContext = createContext<LearningContextType | undefined>(undefined);

export function LearningContextProvider({children}: { children: ReactNode }) {

    /* State and Context */

    /*Functions here*/

    const getModules = async () => {
        try {
            const response = await api.get("/modules");
            return response.data;
        } catch (error) {
            console.error("Error fetching modules:", error);
            throw error;
        }
    }

    const getAvailableModules = async () => {
        try {
            const response = await api.get("/modules/available");
            return response.data;
        } catch (error) {
            console.error("Error fetching available modules:", error);
            throw error;
        }
    }

    const getModuleDetails = async (moduleID: string) => {
        try {
            const response = await api.get(`/modules/${moduleID}`);
            return response.data;
        } catch (error) {
            console.error("Error fetching module details:", error);
            throw error;
        }
    }

    const getModuleFiles = async (moduleID: string) => {
        try {
            const response = await api.get(`/modules/${moduleID}/files`);
            return response.data;
        } catch (error) {
            console.error("Error fetching module files:", error);
            throw error;
        }
    }

    const getModuleFile = async (moduleID: string, fileName: string) => {
        try {
            const response = await api.get(`/modules/${moduleID}/files/${fileName}/view`, {responseType: 'blob'});
            return URL.createObjectURL(response.data);
        } catch (error) {
            console.error("Error fetching module file:", error);
            throw error;
        }
    }

    const postAssignmentFiles = async (moduleID: string, files: File[]) => {
        try {
            console.log(files);
            for (const file of files) {
                const formData = new FormData();
                formData.append("file", file);
                await api.post(`/modules/${moduleID}/assignments`, formData, {
                    headers: {
                        'Content-Type': 'multipart/form-data'
                    }
                });
            }
            return "Files uploaded successfully";
        } catch (error) {
            console.error("Error uploading assignment files:", error);
            throw error;
        }
    }

    const getMyProgressOnModule = async (moduleID: string) => {
        try {
            const response = await api.get(`/users/me/progress/${moduleID}`);
            return response.data;
        } catch (error) {
            if (error.response && error.response.status === 404) {
                return null; // No progress found for this module
            }
            console.error("Error fetching module progress:", error);
            throw error;
        }
    }

    const postMyProgressOnModule = async (moduleID: string, status: string) => {
        try {
            const response = await api.post(`/users/me/progress/${moduleID}`, {status});
            return response.data;
        } catch (error) {
            console.error("Error posting module progress:", error);
            throw error;
        }
    }
    return (
        <LearningContext.Provider
            value={{
                getModules,
                getAvailableModules,
                getModuleDetails,
                getModuleFiles,
                getModuleFile,
                postAssignmentFiles,
                getMyProgressOnModule,
                postMyProgressOnModule,
            }}>
            {children}
        </LearningContext.Provider>
    )
}


export function useLearning() {
    const context = useContext(LearningContext);
    if (!context) {
        throw new Error("useLearningContext must be used within a LearningContextProvider");
    }
    return context;
}