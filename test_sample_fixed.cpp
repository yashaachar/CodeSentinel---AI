#include <iostream>
#include <string>
using namespace std;

int divide(int a, int b) {
    if (b == 0) {
        throw runtime_error("Division by zero");
    }
    return a / b;
}

void memoryLeak() {
    int* arr = new int[100];
    for (int i = 0; i < 100; i++) {
        arr[i] = i * 2;
    }
    delete[] arr;
}

int main() {
    int x = 0;  
    cout << x << endl;

    string s = "hello";
    if (s == "hello") {
        try {
            cout << divide(10, 0) << endl;  
        } catch (const exception& e) {
            cout << "Caught exception: " << e.what() << endl;
        }
    }

    memoryLeak();

    int nums[5] = {1, 2, 3, 4, 5};
    try {
        if (10 < 5) {
            cout << nums[10] << endl;  
        } else {
            cout << "Out of bounds access" << endl;
        }
    } catch (...) {
        cout << "An error occurred" << endl;
    }

    return 0;
}