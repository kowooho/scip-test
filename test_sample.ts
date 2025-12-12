
/**
 * User service class.
 */
class UserService {
    /**
     * Finds a user by ID.
     * @param id User ID
     */
    findUser(id: string): User {
        return db.find(id);
    }

    private validate(user: User): boolean {
        return user.age > 18;
    }
}

function helper(data: any) {
    console.log(data);
}
