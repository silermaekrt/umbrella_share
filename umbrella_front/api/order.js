import {get } from '@/utils/request'

export const getOrderList = (pageNum, pageSize, status) => {
    return get('/orders', {
        page_num: pageNum,
        page_size: pageSize,
        status: status || ''
    })
}

export const getOrderDetail = (orderId) => {
    return get(`/orders/${orderId}`)
}

export const getCurrentOrder = () => {
    return get('/orders/current')
}