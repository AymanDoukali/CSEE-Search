import Breadcrumbs from "../../components/ui/Breadcrumbs.tsx";

function LearningPage() {
    return (
        <div className="px-4">
            <Breadcrumbs links={[{label: "Acceuil", url: "/"},
                {label: "Formations", url: "/learning"},]}/>

            <h1 className="text-3xl md:text-5xl font-bold text-center mb-4 text-primary">Formation</h1>
            <div className="py-4">
                {/*PageContent*/}
            </div>
        </div>
    );
}

export default LearningPage;