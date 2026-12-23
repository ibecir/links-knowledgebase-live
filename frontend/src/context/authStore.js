import { create } from 'zustand'
import { persist } from 'zustand/middleware'
import * as api from '../services/api.js'

export const useAuthStore = create(
  persist(
    (set) => ({
      user: null,
      token: null,
      login: async (email) => {
        const { access_token, user } = await api.login(email)
        set({ token: access_token, user })
      },
      logout: () => set({ token: null, user: null }),
    }),
    { name: 'link-manager-auth', partialize: ({ user, token }) => ({ user, token }) },
  ),
)
