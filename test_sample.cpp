#include <iostream>
#include <string>
using namespace std;

// Intentionally buggy code for testing CodeSentinel

int divide(int a, int b) {
    return a / b;  // no zero-check
}

void memoryLeak() {
    int* arr = new int[100];
    for (int i = 0; i < 100; i++) {
        arr[i] = i * 2;
    }
    // forgot delete[] arr
}

int main() {
    int x;  // uninitialized
    cout << x << endl;

    string s = "hello";
    if (s == "hello") {
        cout << divide(10, 0) << endl;  // will crash
    }

    memoryLeak();

    int nums[5] = {1, 2, 3, 4, 5};
    cout << nums[10] << endl;  // out of bounds

    return 0;
}
// small change 
