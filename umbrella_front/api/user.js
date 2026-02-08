import { get, post, TOKEN_KEY, USER_INFO_KEY } from '@/utils/request'

export const wxLogin = (jsCode, nickname, avatar) => {
  return post('/user/wx_login', {
    js_code: jsCode,
    nickname: nickname || '',
    avatar: avatar || ''
  })
}

export const getProfile = () => {
  return get('/user/profile')
}

export const getCredit = () => {
  return get('/user/credit')
}

