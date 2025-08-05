import {useAuth} from '../../context/AuthContext'
import {Navigate, Outlet} from 'react-router-dom'
import TrainLoader from '../../components/ui/TrainLoader'

export default function RequireAdmin() {
    const {user, loading} = useAuth()
    if (loading) return <TrainLoader/>
    if (!user || user.role !== 'admin') {
        return <Navigate to="/" replace/>
    }
    return <Outlet/>
}