export interface LearningModule {
    id:number,
    title: string,
    description: string,
    is_restricted: boolean,
    folder_name: string,
    created_at: string,
    updated_at: string,
    metiers?: string[],
    prerequisites?: LearningModule[],
}
export interface LearningContextType {
    getModules: () => Promise<LearningModule[]>;
    getAvailableModules: () => Promise<LearningModule[]>;
    getModuleDetails: (moduleID: string) => Promise<LearningModule>;
    getModuleFiles: (moduleID: string) => Promise<string[]>;
    getModuleFile: (moduleID: string, fileName: string) => Promise<string>;
}