#include <memory>
#include <iostream>

#include "rclcpp/rclcpp.hpp"
#include "sensor_msgs/msg/joy.hpp"

class JoySubscriber : public rclcpp::Node
{
public:
    JoySubscriber() : Node("joy_subscriber")
    {
        subscription_ = this->create_subscription<sensor_msgs::msg::Joy>(
            "/joy",
            10,
            std::bind(&JoySubscriber::callback, this, std::placeholders::_1));

        RCLCPP_INFO(this->get_logger(), "Joy Subscriber Start!");
    }

private:
    void callback(const sensor_msgs::msg::Joy::SharedPtr msg)
    {
        std::cout << "Axes: ";
        for (float value : msg->axes)
        {
            std::cout << value << " ";
        }

        std::cout << "\nButtons: ";
        for (int value : msg->buttons)
        {
            std::cout << value << " ";
        }

        std::cout << "\n------------------------" << std::endl;
    }

    rclcpp::Subscription<sensor_msgs::msg::Joy>::SharedPtr subscription_;
};

int main(int argc, char * argv[])
{
    rclcpp::init(argc, argv);

    rclcpp::spin(std::make_shared<JoySubscriber>());

    rclcpp::shutdown();
    return 0;
}