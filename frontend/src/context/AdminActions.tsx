import {createContext, type ReactNode, useContext, useEffect, useState} from "react";
import api from "../services/apiClient.tsx";
import type {AdminActionsType, File, Metier} from "../types/adminActions.tsx";

const AdminActions = createContext<AdminActionsType | undefined>(undefined);

export function AdminActionsProvider({children}: { children: ReactNode }) {

    /* State and Context */
    const [metiers, setMetiers] = useState<Metier[]>([]);

    useEffect(() => {
        const fetchMetiers = async () => {
            try {
                const fetchedMetiers = await getMetiers();
                setMetiers(fetchedMetiers);
            } catch (error) {
                console.error("Failed to fetch metiers:", error);
            }
        };

        fetchMetiers();
    }, []);
    /*Functions here*/

    /* Metier Management */
    const getMetiers = async () => {
        try {
            const response = await api.get('/metiers');
            return response.data;
        } catch (error) {
            console.error("Error fetching metiers:", error);
            throw error;
        }
    }

    const addMetier = async (metier: string) => {
        try {
            console.log(metier);
            const response = await api.post('/metiers', {name: metier});

            setMetiers(prevMetiers => [...prevMetiers, response.data]);
            return response.data;
        } catch (error) {
            console.error("Error adding metier:", error);
            throw error;
        }
    }

    const deleteMetier = async (metier: string) => {
        try {
            const response = await api.delete(`/metiers/${metier}`);
            setMetiers(prevMetiers => prevMetiers.filter(m => m.name !== metier));

            return response.data;
        } catch (error) {
            console.error("Error deleting metier:", error);
            throw error;
        }
    }

    /* User Management */
    const getUsers = async () => {
        try {
            const response = await api.get('/users');
            return response.data;
        } catch (error) {
            console.error("Error deleting users:", error);
            throw error;
        }
    }

    const updateUserMetier = async (userId: number, metier: string) => {
        try {
            const response = await api.patch(`/users/${userId}/metier`, {metier});
            return response.data;
        } catch (error) {
            console.error("Error updating user metier:", error);
            throw error;
        }
    }

    const updateUserRole = async (userId: number, role: string) => {
        try {
            const response = await api.patch(`/users/${userId}/role`, {role});
            return response.data;
        } catch (error) {
            console.error("Error updating user role:", error);
            throw error;
        }
    }

    const getUsersProgress = async () => {
        try {
            const response = await api.get('/users/progress');
            return response.data;
        } catch (error) {
            console.error("Error fetching users progress:", error);
            throw error;
        }
    }

    const getUserModuleAssignments = async (userId: number, moduleId: number) => {
        try {
            const response = await api.get<File[]>(`/modules/${moduleId}/assignments/${userId}/files`);
            return response.data;
        } catch (error) {
            console.error("Error fetching user module assignments:", error);
            throw error;
        }
    }

    const getUserModuleAssignment = async (userId: number, moduleId: number, fileName: string) => {
        try {
            const response = await api.get(`/modules/${moduleId}/assignments/${userId}/files/${fileName}`, {responseType: 'blob'});
            return URL.createObjectURL(response.data);
        } catch (error) {
            console.error("Error fetching user module assignment:", error);
            throw error;
        }
    }

    const postValidation = async (userId: number, moduleId: number) => {
        try {
            const response = await api.post(`/modules/${moduleId}/assignments/${userId}/validate`);
            return response.data;
        } catch (error) {
            console.error("Error validating user module assignment:", error);
            throw error;
        }
    }

    /* Module Metier and Prerequisite Management */
    const postModuleMetier = async (moduleId: number, metierId: number) => {
        try {
            const response = await api.post(`/modules/${moduleId}/metiers`, {metier_id: metierId});
            return response.data;
        } catch (error) {
            console.error("Error adding metier to module:", error);
            throw error;
        }
    };

    const deleteModuleMetier = async (moduleId: number, metierId: number) => {
        try {
            const response = await api.delete(`/modules/${moduleId}/metiers/${metierId}`);
            return response.data;
        } catch (error) {
            console.error("Error deleting metier from module:", error);
            throw error;
        }
    };

    const postModulePrerequisite = async (moduleId: number, requiredModuleId: number) => {
        try {
            const response = await api.post(`/modules/${moduleId}/prerequisites`, {required_module_id: requiredModuleId});
            return response.data;
        } catch (error) {
            console.error("Error adding prerequisite to module:", error);
            throw error;
        }
    };

    const deleteModulePrerequisite = async (moduleId: number, requiredModuleId: number) => {
        try {
            const response = await api.delete(`/modules/${moduleId}/prerequisites/${requiredModuleId}`);
            return response.data;
        } catch (error) {
            console.error("Error deleting prerequisite from module:", error);
            throw error;
        }
    }

    const updateModuleMetadata = async (moduleId: number, metadata: any) => {
        try {
            const response = await api.patch(`/modules/${moduleId}`, metadata);
            return response.data;
        } catch (error) {
            console.error("Error updating module metadata:", error);
            throw error;
        }
    }

    const deleteModule = async (moduleId: number) => {
        try {
            const response = await api.delete(`/modules/${moduleId}`);
            return response.data;
        } catch (error) {
            console.error("Error deleting module:", error);
            throw error;
        }
    }

    const createModule = async (moduleData: any) => {
        try {
            const response = await api.post('/modules', moduleData);
            return response.data;
        } catch (error) {
            console.error("Error creating module:", error);
            throw error;
        }
    }

    const refuseAssignment = async (userId: number, moduleId: number) => {
        try {
            const response = await api.patch(`/users/${userId}/progress/${moduleId}`, {status: "started"});
            return response.data;
        } catch (error) {
            console.error("Error refusing assignment:", error);
            throw error;
        }
    }

    const deleteAssignment = async (userId: number, moduleId: number) => {
        try {
            const response = await api.delete(`/modules/${moduleId}/assignments/${userId}`);
            return response.data;
        } catch (error) {
            console.error("Error deleting assignment:", error);
            throw error;
        }
    }

    return (
        <AdminActions.Provider
            value={{
                addMetier,
                deleteMetier,
                metiers,
                getUsers,
                updateUserMetier,
                updateUserRole,
                getUsersProgress,
                getUserModuleAssignments,
                getUserModuleAssignment,
                postValidation,
                postModuleMetier,
                deleteModuleMetier,
                postModulePrerequisite,
                deleteModulePrerequisite,
                updateModuleMetadata,
                deleteModule,
                createModule,
                refuseAssignment,
                deleteAssignment
            }}>
            {children}
        </AdminActions.Provider>
    )
}


export function useAdminActions() {
    const context = useContext(AdminActions);
    if (!context) {
        throw new Error("useAdminActions must be used within a AdminActionsProvider");
    }
    return context;
}