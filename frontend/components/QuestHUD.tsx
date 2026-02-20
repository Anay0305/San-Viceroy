'use client';

/**
 * GTA-Style Quest HUD
 * Shows active quests, rewards, and completion notifications
 */

import { motion, AnimatePresence } from 'framer-motion';
import { QuestData, QuestCompletedData } from '@/lib/useWebSocket';

interface QuestHUDProps {
  currentQuest: QuestData | null;
  completedQuests: QuestCompletedData[];
  onRequestQuest: () => void;
  connected: boolean;
}

export default function QuestHUD({
  currentQuest,
  completedQuests,
  onRequestQuest,
  connected
}: QuestHUDProps) {
  const latestCompletion = completedQuests[completedQuests.length - 1];

  return (
    <div className="absolute top-0 left-0 w-full h-full pointer-events-none">
      {/* Connection Status */}
      <div className="absolute top-4 right-4 pointer-events-auto">
        <div
          className={`px-4 py-2 rounded-lg font-mono text-sm ${
            connected
              ? 'bg-green-500/20 text-green-400 border border-green-500/50'
              : 'bg-red-500/20 text-red-400 border border-red-500/50'
          }`}
        >
          {connected ? '🟢 CONNECTED' : '🔴 DISCONNECTED'}
        </div>
      </div>

      {/* Active Quest Panel */}
      <AnimatePresence>
        {currentQuest && (
          <motion.div
            initial={{ x: -400, opacity: 0 }}
            animate={{ x: 0, opacity: 1 }}
            exit={{ x: -400, opacity: 0 }}
            transition={{ type: 'spring', stiffness: 100, damping: 20 }}
            className="absolute left-8 top-1/4 w-96 pointer-events-auto"
          >
            <div className="bg-gradient-to-br from-yellow-900/90 to-orange-900/90 border-2 border-yellow-500/70 rounded-lg p-6 shadow-2xl backdrop-blur">
              {/* Quest Header */}
              <div className="flex items-center gap-3 mb-4">
                <div className="text-4xl">⚠️</div>
                <div>
                  <h2 className="text-yellow-400 font-bold text-xl tracking-wider">
                    ACTIVE QUEST
                  </h2>
                  <p className="text-yellow-200/70 text-sm">
                    {currentQuest.zone_data.name}
                  </p>
                </div>
              </div>

              {/* Quest Text */}
              <div className="bg-black/40 p-4 rounded mb-4">
                <p className="text-white text-base leading-relaxed">
                  {currentQuest.quest}
                </p>
              </div>

              {/* Reward & Progress */}
              <div className="flex justify-between items-center">
                <div>
                  <p className="text-yellow-300 text-sm">REWARD</p>
                  <p className="text-white font-bold text-2xl">
                    {currentQuest.zone_data.base_reward.toLocaleString()} CP
                  </p>
                </div>
                <div className="text-right">
                  <p className="text-yellow-300 text-sm">ZONE LOAD</p>
                  <p className="text-white font-bold text-xl">
                    {currentQuest.zone_data.current_load}/{currentQuest.zone_data.capacity}
                  </p>
                </div>
              </div>

              {/* Animated border glow */}
              <div className="absolute inset-0 rounded-lg border-2 border-yellow-500/30 animate-pulse pointer-events-none" />
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Quest Completed Notification */}
      <AnimatePresence>
        {latestCompletion && (
          <motion.div
            key={latestCompletion.timestamp}
            initial={{ scale: 0, rotate: -180, opacity: 0 }}
            animate={{ scale: 1, rotate: 0, opacity: 1 }}
            exit={{ y: -100, opacity: 0 }}
            transition={{ type: 'spring', stiffness: 200, damping: 15 }}
            className="absolute top-1/2 left-1/2 transform -translate-x-1/2 -translate-y-1/2 pointer-events-auto"
          >
            <div className="bg-gradient-to-br from-green-600/95 to-emerald-700/95 border-4 border-green-400 rounded-2xl p-8 shadow-2xl text-center min-w-[400px]">
              <motion.div
                animate={{
                  scale: [1, 1.2, 1],
                  rotate: [0, 10, -10, 0]
                }}
                transition={{ duration: 0.5, repeat: Infinity }}
                className="text-8xl mb-4"
              >
                🎉
              </motion.div>

              <h2 className="text-white font-black text-4xl mb-2 tracking-wider">
                QUEST COMPLETE!
              </h2>

              <p className="text-green-200 text-xl mb-4">{latestCompletion.message}</p>

              <div className="bg-black/30 py-4 px-8 rounded-lg">
                <p className="text-green-300 text-sm mb-1">REWARD EARNED</p>
                <p className="text-white font-black text-5xl">
                  +{latestCompletion.reward.toLocaleString()}
                </p>
                <p className="text-green-300 text-xl">CIVIC POINTS</p>
              </div>

              <motion.div
                animate={{
                  opacity: [0.5, 1, 0.5]
                }}
                transition={{ duration: 1, repeat: Infinity }}
                className="mt-6 text-green-200 text-sm"
              >
                (Auto-closing in 5 seconds)
              </motion.div>
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Request Quest Button (when no active quest) */}
      {!currentQuest && connected && (
        <motion.div
          initial={{ y: 100, opacity: 0 }}
          animate={{ y: 0, opacity: 1 }}
          className="absolute bottom-8 left-1/2 transform -translate-x-1/2 pointer-events-auto"
        >
          <button
            onClick={onRequestQuest}
            className="bg-gradient-to-r from-red-600 to-orange-600 hover:from-red-500 hover:to-orange-500 text-white font-bold text-xl px-12 py-6 rounded-xl border-2 border-red-400 shadow-2xl transition-all duration-200 hover:scale-105 active:scale-95"
          >
            <span className="flex items-center gap-3">
              <span className="text-3xl">🎯</span>
              REQUEST QUEST
            </span>
          </button>
        </motion.div>
      )}

      {/* Total Rewards Counter (Bottom Right) */}
      <div className="absolute bottom-8 right-8 pointer-events-auto">
        <div className="bg-black/80 border-2 border-yellow-500/50 rounded-lg p-4 text-right">
          <p className="text-yellow-400 text-sm mb-1">TOTAL EARNED</p>
          <p className="text-white font-black text-3xl">
            {completedQuests
              .reduce((sum, q) => sum + q.reward, 0)
              .toLocaleString()}
          </p>
          <p className="text-yellow-300 text-sm">CIVIC POINTS</p>

          <div className="mt-3 pt-3 border-t border-yellow-500/30">
            <p className="text-yellow-400 text-xs">QUESTS COMPLETED</p>
            <p className="text-white font-bold text-xl">{completedQuests.length}</p>
          </div>
        </div>
      </div>

      {/* Mini Quest Log (Top Left) */}
      {completedQuests.length > 0 && (
        <div className="absolute top-32 left-8 pointer-events-auto max-w-xs">
          <div className="bg-black/70 border border-green-500/30 rounded p-3">
            <h3 className="text-green-400 font-bold text-sm mb-2">RECENT COMPLETIONS</h3>
            <div className="space-y-1 max-h-32 overflow-y-auto">
              {completedQuests.slice(-5).reverse().map((quest, idx) => (
                <div
                  key={quest.timestamp}
                  className="text-green-300 text-xs flex justify-between items-center"
                >
                  <span>✅ {quest.zone}</span>
                  <span className="text-white font-bold">+{quest.reward}</span>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* Crisis Alert Banner (Top) */}
      <motion.div
        initial={{ y: -100 }}
        animate={{ y: 0 }}
        className="absolute top-0 left-0 right-0 bg-red-900/90 border-b-4 border-red-500 py-3 px-6 pointer-events-auto"
      >
        <div className="flex items-center justify-center gap-4">
          <motion.span
            animate={{ opacity: [1, 0.3, 1] }}
            transition={{ duration: 1, repeat: Infinity }}
            className="text-3xl"
          >
            🚨
          </motion.span>
          <p className="text-white font-bold text-lg tracking-wider">
            EMERGENCY EVACUATION IN PROGRESS
          </p>
          <motion.span
            animate={{ opacity: [1, 0.3, 1] }}
            transition={{ duration: 1, repeat: Infinity }}
            className="text-3xl"
          >
            🚨
          </motion.span>
        </div>
        <p className="text-center text-red-200 text-sm mt-1">
          San Viceroy Survival Pass Active • Complete quests to earn rewards
        </p>
      </motion.div>
    </div>
  );
}
