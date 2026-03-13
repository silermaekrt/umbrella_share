import {get, post } from '@/utils/request'

export const returnUmbrella = (orderId, stationReturnId) => {
    return post('/umbrellas/return_', {
        order_id: orderId,
        station_return_id: stationReturnId
    })
}