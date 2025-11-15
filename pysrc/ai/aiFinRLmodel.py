def stop_training(self):
        """停止训练"""
        try:
            self.training_logger.info(f"收到停止信号，任务 {self.task_id} 将立即停止")
            
            # 设置停止标志
            self.set_stop_flag(self.task_id)
            self._training_status = 'stopping'
            
            # 发送停止中状态
            self._emit_progress_event(self.current_progress)
            
            # 安全地清理资源
            if hasattr(self, 'agent') and self.agent is not None:
                if hasattr(self.agent, 'model') and self.agent.model is not None:
                    try:
                        self.agent.model = None
                        if hasattr(self.agent, 'target_model'):
                            self.agent.target_model = None
                    except Exception as e:
                        self.training_logger.warning(f"清理模型资源时发生警告: {str(e)}")
            
            # 清理环境
            if hasattr(self, 'env') and self.env is not None:
                try:
                    # 确保环境知道任务已停止
                    self.env.task_id = self.task_id
                    self.env = None
                except Exception as e:
                    self.training_logger.warning(f"清理环境资源时发生警告: {str(e)}")
            
            self._training_status = 'stopped'
            
            # 发送已停止状态
            self._emit_stopped_event('训练已停止')
            
            # 更新任务状态
            TaskService.update_task_status(
                task_id=self.task_id,
                status='stopped',
                message='训练已停止',
                progress=0,
                use_new_session=True
            )
            
            return True
            
        except Exception as e:
            self._emit_error_event(str(e), "停止训练时发生错误")
            return False
        finally:
            # 确保注销训练器实例
            self.unregister_trainer(self.task_id) 