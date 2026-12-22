#include <LazyOrm/SqliteLazy.h>
#include <vector>
#include <string>
#include <iostream>

int main() {

    LazyOrm::SqliteLazy readData;
    readData[LazyOrm::SELECT]="students";
    readData<<"name"<<"age";

    std::cout<<"SQL: "<<readData.queryString()<<std::endl;

    return 0;
}
