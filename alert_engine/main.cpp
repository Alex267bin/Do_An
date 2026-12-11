#include <iostream>
#include <string>
int main(){std::cout<<"C++ Alert Engine: NORMAL, DISTRACTED, DROWSY, QUIT\n";std::string s;while(std::cin>>s){if(s=="QUIT")break;if(s=="DROWSY")std::cout<<"RED LED ON | BUZZER CONTINUOUS\n";else if(s=="DISTRACTED")std::cout<<"YELLOW LED ON | BUZZER PULSE\n";else std::cout<<"GREEN LED ON | BUZZER OFF\n";}return 0;}
