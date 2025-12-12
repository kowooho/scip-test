
import React from 'react';

const useMenu = () => {
    const [menu, setMenu] = useState([]);

    useEffect(() => {
        console.log("Effect");
    }, []);

    return menu;
};

function normalFunc() {
    return "hello";
}

class MyClass {
    method() {
        return 1;
    }

    arrowField = () => {
        return 2;
    }
}
