import {get, post, upload, TOKEN_KEY, USER_INFO_KEY } from '@/utils/request'

/**
 * 微信登录（支持头像上传）
 * @param {string} jsCode - 微信登录凭证
 * @param {string} nickname - 用户昵称
 * @param {string} avatarUrl - 用户头像URL（已上传到后端的静态资源URL）
 * @returns {Promise}
 */
export const wxLogin = (jsCode, nickname, avatarUrl) => {
    return post('/user/wx_login', {
        js_code: jsCode,
        nickname: nickname || '',
        avatar: avatarUrl || ''
    })
}

/**
 * 上传用户头像到后端（支持文件路径或Base64）
 * @param {string} filePath - 微信临时文件路径
 * @returns {Promise<string>} 返回上传后的静态资源URL
 */
export const uploadAvatar = (filePath) => {
    return upload('/user/avatar', filePath, 'avatar', {}, true)
}

export const getProfile = () => {
    return get('/user/profile')
}

export const getCredit = () => {
    return get('/user/credit')
}

/**
 * 更新用户信息（完善资料）
 * @param {number} userId - 用户ID
 * @param {string} nickname - 用户昵称
 * @param {string} avatarUrl - 用户头像URL（必须是已上传到后端的静态资源URL）
 * @returns {Promise}
 */
export const updateUserInfo = (userId, nickname, avatarUrl) => {
    return post('/user/update_info', {
        user_id: userId,
        nickname: nickname,
        avatar: avatarUrl
    })
}