import "../../styles/index.css"

function LoginLayout() {
    return (
        <div className="flex h-screen w-screen items-center justify-center bg-gray-100">
        <div className="w-full max-w-md p-6 bg-white rounded-lg shadow-md">
            <h1 className="text-2xl font-bold text-center mb-6">Login</h1>
            {/* Login form goes here */}
        </div>
        </div>
    );
}

export default LoginLayout;