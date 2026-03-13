import { get, post, upload, TOKEN_KEY, USER_INFO_KEY, BASE_URL } from '@/utils/request'

/**
 * 处理头像URL，返回可用于小程序 <image :src> 的地址
 *
 * 支持：
 * - 微信 chooseAvatar 返回的临时路径：wxfile://...
 * - dataURL: data:image/...
 * - 绝对URL：http/https
 * - 本地静态资源：/static/...
 * - 后端返回的相对路径：media/... 或 avatars/...
 */
export const processAvatarUrl = (url) => {
    if (!url || typeof url !== 'string') return '/static/default-avatar.png'

    const trimmedUrl = url.trim()
    if (!trimmedUrl) return '/static/default-avatar.png'

    // 小程序本地临时文件 / dataURL / file scheme：必须原样返回，不能拼接 BASE_URL
    if (
        trimmedUrl.startsWith('wxfile://') ||
        trimmedUrl.startsWith('file://') ||
        trimmedUrl.startsWith('data:image/')
    ) {
        return trimmedUrl
    }

    // 如果已经是完整URL或本地静态资源路径，直接返回
    if (trimmedUrl.startsWith('http://') || trimmedUrl.startsWith('https://') || trimmedUrl.startsWith('/')) {
        return trimmedUrl
    }

    // 相对路径，添加服务器地址前缀
    return BASE_URL.replace('/api/v1', '') + '/' + trimmedUrl
}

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

/**
 * 使用 Base64 方式上传用户头像（解决微信临时文件无法被服务器访问的问题）
 * @param {string} filePath - 微信临时文件路径
 * @returns {Promise<string>} 返回上传后的静态资源URL
 */
export const uploadAvatarBase64 = (filePath) => {
    return new Promise((resolve, reject) => {
        // 将临时文件路径转换为 Base64
        uni.getFileSystemManager().readFile({
            filePath: filePath,
            encoding: 'base64',
            success: (res) => {
                // 获取文件扩展名
                const ext = filePath.split('.').pop().toLowerCase()
                const mimeType = ext === 'png' ? 'image/png' : 'image/jpeg'
                const filename = `avatar.${ext}`
                
                // 构造 Base64 数据
                const base64Data = `data:${mimeType};base64,${res.data}`
                
                // 调用 Base64 上传接口
                post('/user/avatar_base64', {
                    image: base64Data,
                    filename: filename
                }).then((data) => {
                    // 后端返回 {code: 200, data: {avatar: 'http://...'}}
                    // 需要提取 data.avatar 而不是整个 data 对象
                    if (data && data.avatar) {
                        resolve(data.avatar)
                    } else {
                        resolve(data)
                    }
                }).catch((err) => {
                    reject(err)
                })
            },
            fail: (err) => {
                console.error('读取文件失败:', err)
                reject(new Error('读取头像文件失败'))
            }
        })
    })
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