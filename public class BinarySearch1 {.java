public class BinarySearch1 {
 public static void main(String[] args) {
 int[] arr = {10, 20, 30, 40, 50};
 int target = 30;git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO.git
git push -u origin main
 int low = 0;
 int high = arr.length - 1;
 while(low <= high) {
 int mid = (low + high) / 2;
 if(arr[mid] == target) {
 System.out.println("Element Found at index " + mid);
 break;
 }
 else if(arr[mid] < target) {
 low = mid + 1;
 }
 else {
 high = mid - 1;
 }
 }
 }
}
