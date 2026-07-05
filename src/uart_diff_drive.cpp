#include "hardware_interface/system_interface.hpp"
#include "rclcpp/rclcpp.hpp"
#include <vector>
#include <string>
#include <sstream>

class UARTSystem : public hardware_interface::SystemInterface
{
public:

    // 初始化
    hardware_interface::CallbackReturn on_init(
        const hardware_interface::HardwareInfo & info) override
    {
        return hardware_interface::CallbackReturn::SUCCESS;
    }

    // 設定狀態
    std::vector<hardware_interface::StateInterface> export_state_interfaces() override
    {
        return {
        hardware_interface::StateInterface("left_wheel_joint", "position", &pos_left_),
        hardware_interface::StateInterface("right_wheel_joint", "position", &pos_right_)
        };
    }

    // 可以控制的東西
    std::vector<hardware_interface::CommandInterface> export_command_interfaces() override
    {
        return {
        hardware_interface::CommandInterface("left_wheel_joint", "velocity", &cmd_left_),
        hardware_interface::CommandInterface("right_wheel_joint", "velocity", &cmd_right_)
        };
    }

    // STM32的回傳
    hardware_interface::return_type read(
        const rclcpp::Time &, const rclcpp::Duration &) override
    {
        // UART: E1200,1180
        std::string data = uart_read();

        int l, r;
        if (sscanf(data.c_str(), "E%d,%d", &l, &r) == 2)
        {
            pos_left_ = l;
            pos_right_ = r;
        }

        return hardware_interface::return_type::OK;
    }

    // 傳給STM32
    hardware_interface::return_type write(
        const rclcpp::Time &, const rclcpp::Duration &) override
    {
        // cmd_vel → wheel velocity
        double v = (cmd_left_ + cmd_right_) / 2.0;
        double w = (cmd_right_ - cmd_left_) / 0.3;

        std::string msg = "V" + std::to_string(v) + "W" + std::to_string(w) + "\n";

        uart_write(msg);

        return hardware_interface::return_type::OK;
    }

private:
  double pos_left_ = 0;
  double pos_right_ = 0;
  double cmd_left_ = 0;
  double cmd_right_ = 0;

  std::string uart_read() { return "E0,0"; }
  void uart_write(const std::string &) {}
};