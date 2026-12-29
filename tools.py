from langchain_core.tools import tool

def build_tools(world, chest, inventory):

    @tool
    def read_inventory():
        """Does not take any arguments. Returns python dict with block names and their amout in player inventory"""
        return inventory.blocks

    @tool
    def observe():
        """return s obsevable blocks in the worls nad their amount as dict"""
        return world.blocks

    @tool
    def collect(block: str):
        """takes one argument stirngt block. Block in block name which will be collected from observable world. returns the result of operation"""
        try:
            if world.blocks[block] == 0:
                return f"Amount of {block} blocks in observable world is 0. You cant colect any of these blocks"
            else:
                world.blocks[block] -= 1
                if block in inventory.blocks:
                    inventory.blocks[block] +=1
                else:
                    inventory.blocks[block] = 1

                return f"you have sucssesfully collected 1 {block} in your inventory"
        except Exception as e:
            return f"An erroe during collection block form the worls {e}. No such block name exist in observed world"

    @tool
    def deliver(block: str):
        """takes one block from player inventory and transfer it into the chest. Takes one argument string block name: block: str. return the result of operation"""
        try:
            if inventory.blocks[block] == 0:
                return f"Amount of {block} blocks in your inventory is 0. You cant tranfter any of these blocks in the chest"
            else:
                inventory.blocks[block] -= 1
                if block in chest.blocks:
                    chest.blocks[block] +=1
                else:
                    chest.blocks[block] = 1

                return f"you have sucssesfully transfered 1 {block} from your inventory into chest"
        except Exception as e:
            return f"An error during transfering block form the inventory {e}. No such block name exist in your inventory"
    return [deliver, collect, observe, read_inventory]

