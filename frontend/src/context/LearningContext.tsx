import {createContext, type ReactNode, useContext} from "react";
import api from "../services/apiClient.tsx";
import type {LearningContextType} from "../types/learning.tsx";

const LearningContext = createContext<LearningContextType | undefined>(undefined);

export function LearningContextProvider({children}: { children: ReactNode }) {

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

    return (
        <LearningContext.Provider value={{getModules, getAvailableModules, getModuleDetails, getModuleFiles, getModuleFile}}>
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