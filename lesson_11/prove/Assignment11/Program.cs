using System.Diagnostics;
using System.Collections.Concurrent;
using System.Threading;

namespace assignment11;

public class Assignment11
{
    private const long START_NUMBER = 10_000_000_000;
    private const int RANGE_COUNT = 1_000_000;
    private static int _numbersProcessed = 0;
    private static int _primeCount = 0;
    private static int _numThreads = 10;
    private static ConcurrentQueue<long> _numberQueue = new ConcurrentQueue<long>();

    
    private static bool IsPrime(long n)
    {
        if (n <= 3) return n > 1;
        if (n % 2 == 0 || n % 3 == 0) return false;

        for (long i = 5; i * i <= n; i = i + 6)
        {
            if (n % i == 0 || n % (i + 2) == 0)
                return false;
        }
        return true;
    }

    // Thread method to process numbers and count primes
    private static void DoWork()
    {
        while (true) // Run forever
        {
            if (_numberQueue.TryDequeue(out long num)) // Worker thread attempts to dequeue
            {
                if (num == 0) // 0 signals end of queue to only one thread
                {
                    // Place one negative value per thread on queue to indicate end of queue
                    for (int i = 0; i < _numThreads - 1; i++)
                    {
                        _numberQueue.Enqueue(-1);
                    }
                    break;
                }

                if (num < 0) // Negative number indicates end of queue to all threads
                {
                    break;
                }
                
                Interlocked.Increment(ref _numbersProcessed); // Thread-safe incrementing of numbers processed count
                
                if (IsPrime(num))
                {
                    Interlocked.Increment(ref _primeCount); // Thread-safe incrementing of prime count
                    Console.Write($"{num}, "); // Display prime in line
                }
            }
        }
    }
    
    public static void Main(string[] args)
    {
        // Create list for threads
        List<Thread> threads = new List<Thread>();
        for (int i = 0; i < _numThreads; i++) // for loop to create multiple threads
        {
            Thread newThread = new Thread(DoWork); // Create new thread
            threads.Add(newThread); // Add thread to thread list
        }

        Console.WriteLine("Prime numbers found:");

        var stopwatch = Stopwatch.StartNew();

        // Start threads
        foreach (Thread thread in threads)
            thread.Start();
        
        // Main thread adds numbers to queue
        for (long i = START_NUMBER; i < START_NUMBER + RANGE_COUNT; i++)
        {
            _numberQueue.Enqueue(i);
        }
        
        // Main thread adds 0 to queue to indicate end of queue
        _numberQueue.Enqueue(0);

        // Join threads
        foreach (Thread thread in threads)
            thread.Join();
        
        stopwatch.Stop();

        Console.WriteLine(); // New line after all primes are printed
        Console.WriteLine();

        // Should find 43427 primes for range_count = 1000000
        Console.WriteLine($"Numbers processed = {_numbersProcessed}");
        Console.WriteLine($"Primes found      = {_primeCount}");
        Console.WriteLine($"Total time        = {stopwatch.Elapsed}");        
    }
}