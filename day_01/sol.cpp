#include <algorithm>
#include <cstddef>
#include <fstream>
#include <iostream>
#include <string>
#include <unordered_map>
#include <utility>
#include <vector>

std::unordered_map<int, int> read_input(const std::string& input_file) {
    std::unordered_map<int, int> num_counts;
    std::ifstream in(input_file);
    int num;
    while (in >> num) {
        num_counts[num]++;
    }
    return num_counts;
}

int main() {
    auto num_counts = read_input("input.txt");

    std::vector<std::pair<int, int>> sorted_nums;
    sorted_nums.reserve(num_counts.size());
    for (const auto& [num, count] : num_counts) {
        sorted_nums.emplace_back(count, num);
    }

    std::sort(sorted_nums.begin(), sorted_nums.end());

    std::size_t n = sorted_nums.size();
    if (n < 3) {
        std::cerr << "Expected at least 3 distinct numbers.\n";
        return 1;
    }

    long long prod_1 = 1LL * sorted_nums[n - 1].second * sorted_nums[n - 2].second * sorted_nums[n - 3].second;
    long long prod_2 = 1LL * sorted_nums[0].second * sorted_nums[1].second * sorted_nums[2].second;

    std::ofstream out("out1.txt");
    out << prod_1 << "\n" << prod_2 << "\n";
    return 0;
}
