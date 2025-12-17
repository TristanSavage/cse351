using System.Collections.Concurrent;
using Newtonsoft.Json.Linq;

namespace Assignment14;

public static class Solve
{
    private static readonly HttpClient HttpClient = new()
    {
        Timeout = TimeSpan.FromSeconds(180)
    };
    public const string TopApiUrl = "http://127.0.0.1:8123";

    // This function retrieves JSON from the server
    public static async Task<JObject?> GetDataFromServerAsync(string url)
    {
        try
        {
            var jsonString = await HttpClient.GetStringAsync(url);
            return JObject.Parse(jsonString);
        }
        catch (HttpRequestException e)
        {
            Console.WriteLine($"Error fetching data from {url}: {e.Message}");
            return null;
        }
    }

    // This function takes in a person ID and retrieves a Person object
    // Hint: It can be used in a "new List<Task<Person?>>()" list
    private static async Task<Person?> FetchPersonAsync(long personId)
    {
        var personJson = await Solve.GetDataFromServerAsync($"{Solve.TopApiUrl}/person/{personId}");
        return personJson != null ? Person.FromJson(personJson.ToString()) : null;
    }

    // This function takes in a family ID and retrieves a Family object
    // Hint: It can be used in a "new List<Task<Family?>>()" list
    private static async Task<Family?> FetchFamilyAsync(long familyId)
    {
        var familyJson = await Solve.GetDataFromServerAsync($"{Solve.TopApiUrl}/family/{familyId}");
        return familyJson != null ? Family.FromJson(familyJson.ToString()) : null;
    }

    // =======================================================================================================
    public static async Task<bool> DepthFS(long familyId, Tree tree)
    {
        // // Note: invalid IDs are zero not null
        // // TODO - add your solution here
        // // private static ConcurrentQueue<long> _husbandQueue = new ConcurrentQueue<long>();
        // private static ConcurrentQueue<long> _wifeQueue = new ConcurrentQueue<long>();
        // private static ConcurrentStack<Person> _wifeStack = new ConcurrentStack<Person>();
        // private static ConcurrentQueue<long> _childrenQueue = new ConcurrentQueue<long>();
        //
        // static async void DequeueAddChildren (long childId, Tree tree)
        // {
        //     
        // }
        // static async void DequeueAddStackWife (long wifeId, Tree tree)
        // {
        //     
        // }
        // // static async void DequeueAddHusband (long husId, Tree tree)
        // // {
        // //     
        // // }
        //
        // static async void RecursivelyAddFamilies(long familyId, Tree tree)
        // {
        //     Family? family = await FetchFamilyAsync(familyId);
        //     
        //     // _husbandQueue.Enqueue(family.HusbandId);
        //     _wifeQueue.Enqueue(family.WifeId);
        //     foreach (var childId in family.Children)
        //     {
        //         _childrenQueue.Enqueue(childId);
        //     }
        //     
        //     Person? husband = await FetchPersonAsync(family.HusbandId);
        //     if (husband.ParentId != 0)
        //         RecursivelyAddFamilies(husband.ParentId, tree);
        //     
        //     _wifeStack.TryPop(out var wife);
        //     if (wife.ParentId != 0)
        //         RecursivelyAddFamilies(husband.ParentId, tree);
        //
        //     // return;
        // }
            
            
        // Create list for threads
        // List<Thread> threads = new List<Thread>();
        // for (int i = 0; i < 10; i++) // for loop to create multiple threads
        // {
        //     Thread newThread = new Thread(...); // Create new thread
        //     threads.Add(newThread); // Add thread to thread list
        // }
        
        List<long> IDsList = new List<long>();
        
        
        Family? family0 = await FetchFamilyAsync(familyId);
        Person husband = await FetchPersonAsync(family0.HusbandId); 
        // IDsList.Add(family0.HusbandId);
        // IDsList.Add(family0.WifeId);
        // foreach (var childID in family0.Children)
        //     IDsList.Add(childID);
        
        tree.AddFamily(family0);
        tree.AddPerson(husband);
        // foreach (var ID in IDsList)
        // {
        //     Person? newPerson = await FetchPersonAsync(ID);
        //     tree.AddPerson(newPerson);
        // }
        
        Console.WriteLine(husband.ParentId);
        Console.WriteLine(husband.ParentId);
        Console.WriteLine(husband.ParentId);
        // Family husFam = await FetchFamilyAsync(husband.ParentId);
        // Console.WriteLine(husFam.Id);
        
        
        // Person? hus = await FetchPersonAsync(family0.HusbandId);
        // Person? wife = await FetchPersonAsync(family0.WifeId);
        
        // tree.AddPerson(hus);
        // tree.AddPerson(wife);
        // foreach (var childID in family0.Children)
        // {
            // Person? child = await FetchPersonAsync(childID);
            // tree.AddPerson(child);
        // }

        // Family? family1 = await FetchFamilyAsync(hus.ParentId);
        // Family? family2 = await FetchFamilyAsync(wife.ParentId);
        
        // tree.AddFamily(family1);
        // tree.AddFamily(family2);


        return true;

        // threads = []

        // def thread_depth_recursor(family_id, tree: Tree):
        //     if get_data_from_server(f"{TOP_API_URL}/family/{family_id}") is None:
        //         return

        //     if not tree.does_family_exist(family_id):
        //         new_fam = Family(get_data_from_server(f"{TOP_API_URL}/family/{family_id}"))
        //         tree.add_family(new_fam)

        //         hus = Person(get_data_from_server(f"{TOP_API_URL}/person/{new_fam.get_husband()}"))
        //         tree.add_person(hus)
        //         hus_thread = threading.Thread(target=thread_depth_recursor, args=(hus.get_parentid(), tree))
        //         threads.append(hus_thread)
        //         hus_thread.start()


        //         wife = Person(get_data_from_server(f"{TOP_API_URL}/person/{new_fam.get_wife()}"))
        //         tree.add_person(wife)
        //         wife_thread = threading.Thread(target=thread_depth_recursor, args=(wife.get_parentid(), tree))
        //         threads.append(wife_thread)
        //         wife_thread.start()

        //         if new_fam.children_count() > 0:
        //             for child in new_fam.get_children():
        //                 if not tree.does_person_exist(child):
        //                     new_child = Person(get_data_from_server(f"{TOP_API_URL}/person/{child}"))
        //                     tree.add_person(new_child)

        // first_thread = threading.Thread(target=thread_depth_recursor, args=(family_id_1, tree))
        // threads.append(first_thread)
        // first_thread.start()

        // for t in threads:
        //     t.join()
    }

    // =======================================================================================================
    public static async Task<bool> BreathFS(long famid, Tree tree)
    {
        // Note: invalid IDs are zero not null
        // TODO - add you solution here
        return true;
    }
}
